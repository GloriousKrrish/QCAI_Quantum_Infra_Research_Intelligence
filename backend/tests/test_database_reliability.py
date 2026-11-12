"""
Quantum Estate X — Database Reliability & ACID Concurrency Tests.

Validates:
- WAL mode persistence and PRAGMA settings (busy_timeout 30s, foreign keys ON, synchronous NORMAL)
- Atomic transaction context manager commit and rollback behavior
- High-concurrency multithreaded read/write durability under simulated load (zero database locked errors)
- Foreign key integrity enforcement
- Pagination, soft-delete, and health inspection utilities
Strictly operates on isolated temporary databases to protect production state.
"""

import concurrent.futures
import os
import sqlite3
import tempfile
import threading
import time
import pytest

from backend.app.core.database import (
    BusinessRuleViolationError,
    DatabaseError,
    DatabaseLockTimeoutError,
    EntityConflictError,
    EntityNotFoundError,
    atomic_transaction,
    close_thread_connections,
    execute_read_all,
    execute_read_one,
    execute_write,
    fetch_paginated,
    get_db_connection,
    soft_delete_record,
    verify_database_health,
)


@pytest.fixture
def temp_db():
    """Provides a fresh isolated SQLite database file."""
    fd, path = tempfile.mkstemp(suffix="_test_reliability.db")
    os.close(fd)
    
    # Initialize schema
    conn = get_db_connection(path)
    with conn:
        conn.execute(
            """
            CREATE TABLE parent_records (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE child_records (
                id TEXT PRIMARY KEY,
                parent_id TEXT NOT NULL,
                value REAL NOT NULL,
                is_deleted INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                FOREIGN KEY (parent_id) REFERENCES parent_records(id) ON DELETE CASCADE
            );
            """
        )

    yield path

    # Cleanup
    close_thread_connections()
    for ext in ["", "-wal", "-shm"]:
        p = path + ext
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception:
                pass


def test_wal_mode_and_pragmas(temp_db):
    """Verify production PRAGMAs are strictly applied on connection."""
    conn = get_db_connection(temp_db)
    cur = conn.cursor()

    cur.execute("PRAGMA journal_mode;")
    assert cur.fetchone()[0].lower() == "wal"

    cur.execute("PRAGMA foreign_keys;")
    assert cur.fetchone()[0] == 1

    cur.execute("PRAGMA busy_timeout;")
    assert cur.fetchone()[0] >= 30000

    cur.execute("PRAGMA synchronous;")
    assert cur.fetchone()[0] in (1, 2)  # NORMAL or FULL


def test_atomic_transaction_commit(temp_db):
    """Verify atomic transaction commits data cleanly."""
    with atomic_transaction(db_path=temp_db) as conn:
        conn.execute(
            "INSERT INTO parent_records (id, name, created_at) VALUES (?, ?, ?);",
            ("P1", "Parent 1", "2026-11-11T00:00:00Z"),
        )

    # Read back to verify committed
    record = execute_read_one(
        "SELECT * FROM parent_records WHERE id = ?;",
        ("P1",),
        db_path=temp_db,
    )
    assert record is not None
    assert record["name"] == "Parent 1"


def test_atomic_transaction_rollback_on_error(temp_db):
    """Verify transaction rolls back all operations when an exception is raised."""
    # First insert a baseline record
    execute_write(
        "INSERT INTO parent_records (id, name, created_at) VALUES (?, ?, ?);",
        ("P_BASE", "Baseline Parent", "2026-11-11T00:00:00Z"),
        db_path=temp_db,
    )

    with pytest.raises(ValueError):
        with atomic_transaction(db_path=temp_db) as conn:
            conn.execute(
                "INSERT INTO parent_records (id, name, created_at) VALUES (?, ?, ?);",
                ("P_FAIL", "Should Rollback", "2026-11-11T00:00:00Z"),
            )
            # Deliberately raise exception inside transaction block
            raise ValueError("Deliberate failure to test rollback")

    # Verify P_FAIL was rolled back and does not exist
    record = execute_read_one(
        "SELECT * FROM parent_records WHERE id = ?;",
        ("P_FAIL",),
        db_path=temp_db,
    )
    assert record is None

    # Verify baseline record is intact
    base = execute_read_one(
        "SELECT * FROM parent_records WHERE id = ?;",
        ("P_BASE",),
        db_path=temp_db,
    )
    assert base is not None


def test_foreign_key_enforcement(temp_db):
    """Verify foreign key constraint rejects child records with non-existent parent."""
    with pytest.raises(DatabaseError):
        with atomic_transaction(db_path=temp_db) as conn:
            conn.execute(
                "INSERT INTO child_records (id, parent_id, value, created_at) VALUES (?, ?, ?, ?);",
                ("C1", "NON_EXISTENT_PARENT", 42.0, "2026-11-11T00:00:00Z"),
            )


def test_concurrent_read_write_under_load(temp_db):
    """
    Test 10 concurrent threads executing rapid reads and writes on the WAL database.
    Verifies that write operations queue properly via busy_timeout and zero deadlocks occur.
    """
    # Seed parent record
    execute_write(
        "INSERT INTO parent_records (id, name, created_at) VALUES (?, ?, ?);",
        ("P_CONCURRENT", "Concurrent Parent", "2026-11-11T00:00:00Z"),
        db_path=temp_db,
    )

    num_threads = 10
    writes_per_thread = 15
    errors = []

    def worker(thread_idx: int):
        try:
            for i in range(writes_per_thread):
                child_id = f"C_{thread_idx}_{i}"
                # Write operation with atomic transaction
                with atomic_transaction(db_path=temp_db) as conn:
                    conn.execute(
                        "INSERT INTO child_records (id, parent_id, value, created_at) VALUES (?, ?, ?, ?);",
                        (child_id, "P_CONCURRENT", float(i), "2026-11-11T00:00:00Z"),
                    )

                # Concurrent read
                conn_r = get_db_connection(temp_db)
                cur = conn_r.cursor()
                cur.execute("SELECT COUNT(*) FROM child_records WHERE parent_id = ?;", ("P_CONCURRENT",))
                cnt = cur.fetchone()[0]
                assert cnt > 0
        except Exception as e:
            errors.append((thread_idx, str(e)))
        finally:
            close_thread_connections()

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(worker, t) for t in range(num_threads)]
        concurrent.futures.wait(futures)

    assert len(errors) == 0, f"Concurrent workers encountered errors: {errors}"

    # Verify exact row count
    expected_rows = num_threads * writes_per_thread
    all_children = execute_read_all(
        "SELECT * FROM child_records WHERE parent_id = ?;",
        ("P_CONCURRENT",),
        db_path=temp_db,
    )
    assert len(all_children) == expected_rows


def test_pagination_and_soft_delete(temp_db):
    """Verify pagination calculation and soft-delete support."""
    # Seed parent
    execute_write(
        "INSERT INTO parent_records (id, name, created_at) VALUES (?, ?, ?);",
        ("P_PAGE", "Paging Parent", "2026-11-11T00:00:00Z"),
        db_path=temp_db,
    )

    # Seed 25 children
    for i in range(25):
        execute_write(
            "INSERT INTO child_records (id, parent_id, value, created_at) VALUES (?, ?, ?, ?);",
            (f"C_P_{i:02d}", "P_PAGE", float(i * 10), f"2026-11-11T{i:02d}:00:00Z"),
            db_path=temp_db,
        )

    # Page 1 (size 10)
    page_1 = fetch_paginated("child_records", page=1, page_size=10, db_path=temp_db)
    assert page_1["total_count"] == 25
    assert page_1["page"] == 1
    assert page_1["page_size"] == 10
    assert page_1["total_pages"] == 3
    assert len(page_1["items"]) == 10
    assert page_1["has_next"] is True
    assert page_1["has_previous"] is False

    # Page 3 (size 10)
    page_3 = fetch_paginated("child_records", page=3, page_size=10, db_path=temp_db)
    assert len(page_3["items"]) == 5
    assert page_3["has_next"] is False
    assert page_3["has_previous"] is True

    # Soft delete one record
    success = soft_delete_record("child_records", "id", "C_P_00", db_path=temp_db)
    assert success is True

    # Verify is_deleted flag
    rec = execute_read_one("SELECT * FROM child_records WHERE id = ?;", ("C_P_00",), db_path=temp_db)
    assert rec["is_deleted"] == 1
    assert rec["updated_at"] is not None


def test_database_health_diagnostics(temp_db):
    """Verify health diagnostic utility reports healthy state."""
    health = verify_database_health(temp_db)
    assert health["status"] == "healthy"
    assert health["integrity_check"] == "ok"
    assert health["journal_mode"].lower() == "wal"
    assert health["foreign_keys_enforced"] is True
    assert health["busy_timeout_ms"] >= 30000
    assert health["tables_count"] >= 2

