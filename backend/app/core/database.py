"""
Quantum Estate X — Core Relational Database & Persistence Infrastructure.

Provides enterprise-grade SQLite connection management with:
- Persistent WAL (Write-Ahead Logging) mode
- Normal synchrony for high-performance durability
- 30-second busy timeout to prevent "database is locked" errors under concurrency
- Mandatory Foreign Key constraint enforcement on every connection
- Thread-safe scoped connection pooling
- Atomic transaction context managers with guaranteed automatic rollback
- Generic CRUD, pagination, filtering, and soft-delete helpers
- Application-level database exceptions mapped to clean HTTP responses
"""

from __future__ import annotations

import contextlib
from datetime import datetime, timezone
import json
import logging
import os
import sqlite3
import threading
import time
from typing import Any, Callable, Dict, Generator, List, Optional, Tuple, TypeVar, Union

from backend.app.engines.data_acquisition.config import SQLITE_DB_PATH

logger = logging.getLogger("quantum_estate_x.database")

# Thread-local storage for thread-safe SQLite connections
_thread_local = threading.local()

T = TypeVar("T")


# ═══════════════════════════════════════════════════════════════════════
# DOMAIN EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════

class DatabaseError(Exception):
    """Base class for all persistence and database exceptions."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class EntityNotFoundError(DatabaseError):
    """Raised when an entity with a specific identifier is not found in storage."""
    def __init__(self, entity_type: str, identifier: Any):
        msg = f"{entity_type} with identifier '{identifier}' was not found."
        super().__init__(msg, {"entity_type": entity_type, "identifier": str(identifier)})
        self.entity_type = entity_type
        self.identifier = identifier


class EntityConflictError(DatabaseError):
    """Raised when a unique constraint or conflicting duplicate record is detected."""
    def __init__(self, entity_type: str, field_name: str, value: Any):
        msg = f"{entity_type} with {field_name}='{value}' already exists."
        super().__init__(msg, {"entity_type": entity_type, "field": field_name, "value": str(value)})
        self.entity_type = entity_type
        self.field_name = field_name
        self.value = value


class BusinessRuleViolationError(DatabaseError):
    """Raised when an operation violates domain validation or integrity constraints."""
    def __init__(self, message: str, code: str = "BUSINESS_RULE_VIOLATION", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)
        self.code = code


class DatabaseLockTimeoutError(DatabaseError):
    """Raised when SQLite busy timeout (30s) expires during high concurrent contention."""
    def __init__(self, message: str = "Database lock acquisition timed out. Please retry the operation."):
        super().__init__(message, {"retryable": True})


# ═══════════════════════════════════════════════════════════════════════
# CONNECTION FACTORY & PRAGMA CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════

def configure_sqlite_connection(conn: sqlite3.Connection) -> sqlite3.Connection:
    """
    Applies production PRAGMA configurations to a newly opened SQLite connection.
    Guarantees:
      - WAL journal mode
      - 30000 ms (30s) busy timeout
      - Foreign key enforcement
      - Normal synchronous mode
      - Row factory set to sqlite3.Row for dictionary-like access
    """
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Retrieves or establishes a thread-local SQLite connection with full PRAGMA settings.
    Ensures that each thread reuses its own connection cleanly without thread-crossing errors.
    """
    path = db_path or SQLITE_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    thread_connections = getattr(_thread_local, "connections", None)
    if thread_connections is None:
        thread_connections = {}
        _thread_local.connections = thread_connections

    conn = thread_connections.get(path)
    if conn is None:
        conn = sqlite3.connect(path, timeout=30.0, check_same_thread=False)
        configure_sqlite_connection(conn)
        thread_connections[path] = conn
    else:
        # Verify connection is alive
        try:
            conn.execute("SELECT 1;")
        except (sqlite3.ProgrammingError, sqlite3.OperationalError):
            conn = sqlite3.connect(path, timeout=30.0, check_same_thread=False)
            configure_sqlite_connection(conn)
            thread_connections[path] = conn

    return conn


def close_thread_connections() -> None:
    """Closes all cached connections for the current thread."""
    thread_connections = getattr(_thread_local, "connections", None)
    if thread_connections:
        for conn in thread_connections.values():
            try:
                conn.close()
            except Exception:
                pass
        thread_connections.clear()


# ═══════════════════════════════════════════════════════════════════════
# ATOMIC TRANSACTION CONTEXT MANAGER
# ═══════════════════════════════════════════════════════════════════════

@contextlib.contextmanager
def atomic_transaction(
    conn: Optional[sqlite3.Connection] = None,
    db_path: Optional[str] = None,
) -> Generator[sqlite3.Connection, None, None]:
    """
    Transactional context manager providing true ACID atomicity:
    - Initiates an immediate write lock transaction (BEGIN IMMEDIATE)
    - Automatically executes COMMIT on clean block exit
    - Automatically executes ROLLBACK on any uncaught exception
    - Translates sqlite3.OperationalError: 'database is locked' to DatabaseLockTimeoutError
    - Translates sqlite3.IntegrityError to EntityConflictError where applicable
    """
    active_conn = conn or get_db_connection(db_path)
    
    # Check if a transaction is already active on this connection
    nested = active_conn.in_transaction

    if not nested:
        try:
            active_conn.execute("BEGIN IMMEDIATE;")
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e).lower() or "busy" in str(e).lower():
                raise DatabaseLockTimeoutError() from e
            raise DatabaseError(f"Database operational error: {e}") from e

    try:
        yield active_conn
        if not nested:
            active_conn.commit()
    except Exception as exc:
        if not nested:
            try:
                active_conn.rollback()
            except Exception as rb_exc:
                logger.error(f"Failed to rollback transaction: {rb_exc}")

        # Translate database specific exceptions
        if isinstance(exc, sqlite3.IntegrityError):
            err_msg = str(exc)
            if "UNIQUE constraint failed" in err_msg:
                field = err_msg.split(":")[-1].strip() if ":" in err_msg else "unknown_field"
                raise EntityConflictError(entity_type="Record", field_name=field, value="Duplicate") from exc
            raise DatabaseError(f"Database integrity violation: {exc}") from exc
        elif isinstance(exc, sqlite3.OperationalError):
            if "database is locked" in str(exc).lower() or "busy" in str(exc).lower():
                raise DatabaseLockTimeoutError() from exc
            raise DatabaseError(f"Database operational error: {exc}") from exc

        raise exc


# ═══════════════════════════════════════════════════════════════════════
# GENERIC REPOSITORY & DATA ACCESS HELPERS
# ═══════════════════════════════════════════════════════════════════════

def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[Dict[str, Any]]:
    """Converts a sqlite3.Row instance into a standard Python dictionary."""
    if row is None:
        return None
    return dict(row)


def execute_read_one(
    sql: str,
    params: Tuple[Any, ...] = (),
    db_path: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Executes a single read query and returns the matching row as a dictionary."""
    conn = get_db_connection(db_path)
    cur = conn.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    return row_to_dict(row)


def execute_read_all(
    sql: str,
    params: Tuple[Any, ...] = (),
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Executes a read query and returns all matching rows as dictionaries."""
    conn = get_db_connection(db_path)
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    return [dict(r) for r in rows]


def execute_write(
    sql: str,
    params: Tuple[Any, ...] = (),
    db_path: Optional[str] = None,
) -> int:
    """
    Executes an insert, update, or delete statement within an atomic transaction.
    Returns the number of affected rows.
    """
    with atomic_transaction(db_path=db_path) as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        return cur.rowcount


def fetch_paginated(
    table_name: str,
    page: int = 1,
    page_size: int = 20,
    where_clause: Optional[str] = None,
    where_params: Tuple[Any, ...] = (),
    order_by: str = "created_at DESC",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Provides standard pagination, total count computation, and offset calculation.
    """
    safe_page = max(1, page)
    safe_size = max(1, min(100, page_size))
    offset = (safe_page - 1) * safe_size

    conn = get_db_connection(db_path)
    where_sql = f"WHERE {where_clause}" if where_clause else ""

    count_sql = f"SELECT COUNT(*) FROM {table_name} {where_sql};"
    cur = conn.cursor()
    cur.execute(count_sql, where_params)
    total_count = cur.fetchone()[0]

    select_sql = f"SELECT * FROM {table_name} {where_sql} ORDER BY {order_by} LIMIT ? OFFSET ?;"
    full_params = where_params + (safe_size, offset)
    cur.execute(select_sql, full_params)
    items = [dict(r) for r in cur.fetchall()]

    total_pages = (total_count + safe_size - 1) // safe_size if total_count > 0 else 1

    return {
        "items": items,
        "total_count": total_count,
        "page": safe_page,
        "page_size": safe_size,
        "total_pages": total_pages,
        "has_next": safe_page < total_pages,
        "has_previous": safe_page > 1,
    }


def soft_delete_record(
    table_name: str,
    id_column: str,
    id_value: Any,
    db_path: Optional[str] = None,
) -> bool:
    """
    Applies soft-delete by setting is_deleted=1 and deleted_at timestamp if table supports it,
    or falls back to standard delete if table does not have soft-delete columns.
    """
    conn = get_db_connection(db_path)
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table_name});")
    cols = {row["name"] for row in cur.fetchall()}

    now_iso = datetime.now(timezone.utc).isoformat()

    if "is_deleted" in cols:
        sql = f"UPDATE {table_name} SET is_deleted = 1, updated_at = ? WHERE {id_column} = ?;"
        affected = execute_write(sql, (now_iso, str(id_value)), db_path=db_path)
        return affected > 0
    else:
        sql = f"DELETE FROM {table_name} WHERE {id_column} = ?;"
        affected = execute_write(sql, (str(id_value),), db_path=db_path)
        return affected > 0


def ensure_quantum_optimization_tables(db_path: Optional[str] = None) -> None:
    """
    Ensures that persistence tables for Quantum Optimization experiments exist in SQLite.
    Tables:
      - quantum_facility_location_experiments
      - quantum_resource_allocation_experiments
      - quantum_solver_comparison_experiments
    """
    with atomic_transaction(db_path=db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quantum_facility_location_experiments (
                experiment_id TEXT PRIMARY KEY,
                problem_name TEXT NOT NULL,
                num_candidates INTEGER NOT NULL,
                num_demands INTEGER NOT NULL,
                k_facilities INTEGER NOT NULL,
                best_solver TEXT NOT NULL,
                best_objective REAL NOT NULL,
                is_feasible INTEGER NOT NULL,
                reproducibility_hash TEXT NOT NULL,
                parameters_json TEXT NOT NULL,
                results_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                timestamp REAL NOT NULL
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quantum_resource_allocation_experiments (
                experiment_id TEXT PRIMARY KEY,
                problem_name TEXT NOT NULL,
                num_tasks INTEGER NOT NULL,
                num_resources INTEGER NOT NULL,
                num_variables INTEGER NOT NULL,
                best_solver TEXT NOT NULL,
                best_objective REAL NOT NULL,
                is_feasible INTEGER NOT NULL,
                reproducibility_hash TEXT NOT NULL,
                parameters_json TEXT NOT NULL,
                results_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                timestamp REAL NOT NULL
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quantum_solver_comparison_experiments (
                experiment_id TEXT PRIMARY KEY,
                problem_type TEXT NOT NULL,
                num_variables INTEGER NOT NULL,
                solvers_count INTEGER NOT NULL,
                best_solver TEXT NOT NULL,
                best_objective REAL NOT NULL,
                approximation_ratio REAL,
                reproducibility_hash TEXT NOT NULL,
                parameters_json TEXT NOT NULL,
                results_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                timestamp REAL NOT NULL
            );
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fac_loc_created 
            ON quantum_facility_location_experiments (created_at DESC);
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_res_alloc_created 
            ON quantum_resource_allocation_experiments (created_at DESC);
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_solver_comp_created 
            ON quantum_solver_comparison_experiments (created_at DESC);
        """)


def verify_database_health(db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Runs comprehensive diagnostics on SQLite database health, PRAGMAs, and table inventories.
    """
    conn = get_db_connection(db_path)
    cur = conn.cursor()

    cur.execute("PRAGMA journal_mode;")
    journal_mode = cur.fetchone()[0]

    cur.execute("PRAGMA foreign_keys;")
    foreign_keys = bool(cur.fetchone()[0])

    cur.execute("PRAGMA busy_timeout;")
    busy_timeout = cur.fetchone()[0]

    cur.execute("PRAGMA synchronous;")
    synchronous = cur.fetchone()[0]

    cur.execute("PRAGMA integrity_check;")
    integrity = cur.fetchone()[0]

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = [row[0] for row in cur.fetchall()]

    counts = {}
    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM \"{t}\";")
        counts[t] = cur.fetchone()[0]

    return {
        "status": "healthy" if integrity == "ok" else "corrupt",
        "integrity_check": integrity,
        "journal_mode": journal_mode,
        "foreign_keys_enforced": foreign_keys,
        "busy_timeout_ms": busy_timeout,
        "synchronous_level": synchronous,
        "tables_count": len(tables),
        "entity_counts": counts,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

