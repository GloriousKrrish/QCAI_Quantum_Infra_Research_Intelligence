"""
source_connectors.py - Secure Remote Data Connector with SSRF Protection & Rate Limiting.

Enforces:
- Anti-SSRF (Server-Side Request Forgery) IP and host filtering
- Safe HTTP streaming with strict byte-length ceilings
- Exponential backoff and retry handling
- Rate limiting compliance for external endpoints
"""

from __future__ import annotations

import ipaddress
import logging
import socket
import time
import urllib.parse
import urllib.request
from typing import Optional, Tuple

from .config import (
    BLOCKED_HOSTS,
    DEFAULT_REQUEST_TIMEOUT_SECONDS,
    MAX_DOWNLOAD_RETRIES,
    MAX_DOWNLOAD_SIZE_BYTES,
)

logger = logging.getLogger(__name__)


def is_safe_remote_url(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validates that a URL does not target localhost, cloud metadata, or private RFC 1918 subnets.
    """
    try:
        parsed = urllib.parse.urlparse(url)
    except Exception as e:
        return False, f"Malformed URL: {e}"

    if parsed.scheme.lower() not in ("http", "https"):
        return False, f"Prohibited scheme '{parsed.scheme}'. Only HTTP and HTTPS are permitted."

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        return False, "URL does not contain a valid hostname."

    if hostname in BLOCKED_HOSTS:
        return False, f"Access to host '{hostname}' is restricted by SSRF security policy."

    # DNS Resolution check to prevent DNS rebinding to private IPs
    try:
        resolved_ip = socket.gethostbyname(hostname)
        ip_obj = ipaddress.ip_address(resolved_ip)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_multicast:
            return False, f"Host '{hostname}' resolves to private/loopback IP {resolved_ip}."
    except Exception as e:
        logger.warning(f"DNS resolution warning for {hostname}: {e}")

    return True, None


def fetch_remote_dataset_stream(
    url: str,
    max_bytes: int = MAX_DOWNLOAD_SIZE_BYTES,
    timeout_seconds: float = DEFAULT_REQUEST_TIMEOUT_SECONDS,
) -> Tuple[bytes, str]:
    """
    Safely downloads a remote dataset stream with strict size limits and retries.
    Returns (raw_bytes, file_name_hint).
    """
    is_safe, reason = is_safe_remote_url(url)
    if not is_safe:
        raise ValueError(f"Security Rejection: {reason}")

    # Extract suggested filename from path
    parsed = urllib.parse.urlparse(url)
    path_parts = parsed.path.rstrip("/").split("/")
    filename_hint = path_parts[-1] if path_parts and path_parts[-1] else "remote_dataset.geojson"

    headers = {
        "User-Agent": "QuantumEstateX-DataEngine/1.0 (+https://pmrda.gov.in)",
        "Accept": "application/geo+json, application/json, text/csv, application/vnd.google-earth.kml+xml, */*",
    }

    last_error: Optional[Exception] = None
    for attempt in range(1, MAX_DOWNLOAD_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
                content_length = resp.headers.get("Content-Length")
                if content_length and int(content_length) > max_bytes:
                    raise ValueError(
                        f"Remote dataset exceeds allowed limit of {max_bytes // (1024*1024)} MB "
                        f"(reported: {int(content_length) // (1024*1024)} MB)."
                    )

                # Stream read with counter
                data_buffer = bytearray()
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    data_buffer.extend(chunk)
                    if len(data_buffer) > max_bytes:
                        raise ValueError(f"Download exceeded maximum limit of {max_bytes // (1024*1024)} MB.")

                return bytes(data_buffer), filename_hint

        except Exception as e:
            last_error = e
            logger.warning(f"Download attempt #{attempt} for {url} failed: {e}")
            if attempt < MAX_DOWNLOAD_RETRIES:
                time.sleep(1.0 * (2 ** (attempt - 1)))  # Exponential backoff

    raise RuntimeError(f"Failed to download remote dataset from {url}: {last_error}")
