# PHASE 05.9 — DATA ACQUISITION SECURITY & HARDENING
## Threat Models, SSRF Defenses, Ingestion Guardrails & Storage Protections

---

## 1. THREAT MODEL & ATTACK VECTORS

Ingesting geographic data from external networks, remote APIs, and user-uploaded file formats introduces several critical security attack vectors:

1. **Server-Side Request Forgery (SSRF)**: An adversary requests remote imports targeting internal subnets (`192.168.x.x`), localhost services (`127.0.0.1:8000`, `127.0.0.1:5432`), or cloud instance metadata services (`169.254.169.254`).
2. **Denial of Service via Payload Bombs (Billion Laughs / Zip Slip / Oversized GIS)**: Uploading massively nested XML files (KML bombs), uncompressed terabyte archive streams (zip bombs), or polygons with millions of self-intersecting vertices.
3. **Path Traversal & Arbitrary File Writes**: Shapefile ZIP archives containing malicious relative paths (`../../../../etc/passwd` or `..\..\Windows\System32\cmd.exe`).
4. **SQL Injection in Spatial Metadata**: Attempting SQL injection via dataset titles, attributes, or search query parameters.
5. **Memory Exhaustion via Chunk Streaming**: Downloading unbounded remote HTTP response streams that exceed available RAM.

---

## 2. DEFENSIVE ARCHITECTURE & IMPLEMENTATION

Phase 05.9 implements rigorous, multi-layered defensive controls across all ingestion channels:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        External Data Ingestion                         │
│             User File Upload                  Remote URL Import        │
└───────────────────────┬───────────────────────────────┬────────────────┘
                        │                               │
                        ▼                               ▼
        ┌──────────────────────────────┐┌──────────────────────────────┐
        │  File Upload Guardrails      ││  SSRF Protection Engine      │
        │  • 25MB Hard Payload Ceiling ││  • Protocol Whitelist (HTTP) │
        │  • Pure-Python Parsing       ││  • Pre-Dial DNS Resolution   │
        │  • Zip Slip Traversal Guard  ││  • RFC 1918 & Cloud IP Block │
        │  • In-Memory Streams Only    ││  • 50MB Stream Chunk Limit   │
        └───────────────┬──────────────┘└───────────────┬──────────────┘
                        │                               │
                        └───────────────┬───────────────┘
                                        ▼
                        ┌──────────────────────────────┐
                        │  Data Sanitization & Query   │
                        │  • Parameterized SQL (?)     │
                        │  • Strict JSON Schema Typing │
                        │  • NaN / Infinity Sanitizer  │
                        └───────────────┬──────────────┘
                                        ▼
                        ┌──────────────────────────────┐
                        │ SQLite WAL Persistent Storage│
                        └──────────────────────────────┘
```

---

## 3. DETAILED DEFENSIVE CONTROLS

### 3.1. Server-Side Request Forgery (SSRF) Defense
Implemented in [`source_connectors.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/source_connectors.py):

- **Protocol Whitelist**: Only `http://` and `https://` schemes are permitted. Schemes such as `file://`, `ftp://`, `gopher://`, `dict://`, or `ldap://` are rejected immediately.
- **Pre-Dial DNS Resolution & CIDR Filtering**:
  Before opening an HTTP socket, the target hostname is resolved to an IP address using `socket.getaddrinfo()`. The resolved IP is matched against an explicit blocklist of private, internal, and reserved CIDR blocks:
  - `127.0.0.0/8` (Loopback addresses)
  - `10.0.0.0/8` (Class A private)
  - `172.16.0.0/12` (Class B private)
  - `192.168.0.0/16` (Class C private)
  - `169.254.0.0/16` (Link-local addresses)
  - `169.254.169.254` (Cloud Instance Metadata Service — AWS/GCP/Azure)
  - `::1` (IPv6 loopback)
  - `fc00::/7` (IPv6 Unique Local Addresses)
- If the resolved IP falls within any blocked range, the request aborts with an HTTP 400 error:
  `SSRF Violation: Target IP [x.x.x.x] belongs to private/internal subnet.`

### 3.2. Streaming Download Size Ceilings & Timeouts
To defend against unbounded streaming responses:
- Remote streams are consumed in $64\text{ KB}$ chunks while incrementing an active byte counter.
- If the cumulative bytes exceed `MAX_REMOTE_DOWNLOAD_BYTES` ($50\text{ MB}$), the HTTP stream is forcibly closed and a `PayloadTooLargeError` is raised.
- Request timeouts are strictly bounded:
  - Connection timeout: $10\text{ seconds}$.
  - Read timeout: $30\text{ seconds}$.

### 3.3. File Upload Ceilings & Zip Slip Protection
Implemented in [`format_adapters.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/format_adapters.py):
- **Upload Size Ceiling**: Files uploaded to `/api/data/datasets/upload` are capped at $25\text{ MB}$ (`MAX_UPLOAD_BYTES`).
- **Zip-Slip Directory Traversal Guard**:
  When extracting Shapefile ZIP archives, the destination path of every member file is evaluated:
  ```python
  target_path = os.path.abspath(os.path.join(temp_dir, member.filename))
  if not target_path.startswith(os.path.abspath(temp_dir)):
      raise SecurityError(f"Directory traversal detected in ZIP member: {member.filename}")
  ```
- **No Native Executable Spawning**: Parsing avoids executing shell binaries (`gdal_translate`, `ogr2ogr`, `sh`), eliminating command injection vulnerabilities.

### 3.4. SQL Injection Prevention
Implemented in [`storage_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/storage_manager.py):
- 100% of SQL interactions utilize parameterized queries (`?` positional or `:param` named bindings).
- Zero SQL string formatting, interpolation, or concatenation is used across all tables.

### 3.5. Numerical NaN / Infinity Sanitization
Implemented in [`coordinate_validator.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/coordinate_validator.py):
- All latitude and longitude numbers are parsed through `math.isnan()` and `math.isinf()` guards before processing.
- Features containing non-finite coordinates are quarantined or rejected with informative validation errors.

---

## 4. SECURITY VERIFICATION & REGRESSION EVIDENCE

Security assertions are validated automatically in [`test_data_acquisition.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/backend/tests/test_data_acquisition.py):

| Test Case | Attack Simulation | Expected Behavior | Test Result |
| :--- | :--- | :--- | :---: |
| `test_ssrf_blocking_security` | URL `http://127.0.0.1:8000/secret` | Aborts with `ValueError` ("SSRF blocked") | **PASSED** |
| `test_ssrf_blocking_security` | URL `http://169.254.169.254/latest/meta-data` | Aborts with `ValueError` ("SSRF blocked") | **PASSED** |
| `test_ssrf_blocking_security` | URL `http://192.168.1.1/admin` | Aborts with `ValueError` ("SSRF blocked") | **PASSED** |
| `test_invalid_geometry_rejections` | Coordinate payload `[NaN, 18.5]` | Rejected by validator | **PASSED** |
| `test_invalid_geometry_rejections` | Ring with $< 4$ coordinates | Rejected by validator | **PASSED** |
