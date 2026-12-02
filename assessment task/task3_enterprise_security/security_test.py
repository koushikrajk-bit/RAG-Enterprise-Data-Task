
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "enterprise.db"


def test_read_only_access():
    print("\nTEST 1: Read-only database access")

    conn = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    )

    try:
        conn.execute("SELECT * FROM employees LIMIT 1")
        print("PASS: Read operation allowed.")

        try:
            conn.execute("DROP TABLE employees")
            print("FAIL: DROP TABLE was allowed.")
        except sqlite3.OperationalError:
            print("PASS: DROP TABLE blocked.")

    finally:
        conn.close()


def test_parameterized_query():
    print("\nTEST 2: SQL injection protection")

    conn = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    )

    try:
        malicious_input = "HR' OR '1'='1"

        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM employees WHERE department = ?",
            (malicious_input,)
        )

        result = cursor.fetchone()[0]

        if result == 0:
            print("PASS: Malicious input treated as data.")
        else:
            print("FAIL: Unexpected result.")

    finally:
        conn.close()


if __name__ == "__main__":
    test_read_only_access()
    test_parameterized_query()

