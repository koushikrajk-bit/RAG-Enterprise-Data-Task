
import sqlite3
from pathlib import Path
from openpyxl import load_workbook
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "enterprise.db"
EXCEL_PATH = (
    BASE_DIR.parent
    / "task1_multi_format_ingestion"
    / "data"
    / "employee_data.xlsx"
)


def create_database():
    workbook = load_workbook(EXCEL_PATH, data_only=True)

    employees_sheet = workbook["Employees"]
    leave_sheet = workbook["LeaveData"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT,
            department TEXT,
            role TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leave_balance (
            emp_id INTEGER PRIMARY KEY,
            total_leave INTEGER,
            remaining_leave INTEGER
        )
    """)

    cursor.execute("DELETE FROM employees")
    cursor.execute("DELETE FROM leave_balance")

    for row in employees_sheet.iter_rows(min_row=2, values_only=True):
        emp_id, name, department, role = row[:4]
        if emp_id is not None:
            cursor.execute(
                "INSERT OR REPLACE INTO employees VALUES (?, ?, ?, ?)",
                (emp_id, name, department, role)
            )

    for row in leave_sheet.iter_rows(min_row=2, values_only=True):
        emp_id, total_leave, remaining_leave = row[:3]
        if emp_id is not None:
            cursor.execute(
                "INSERT OR REPLACE INTO leave_balance VALUES (?, ?, ?)",
                (emp_id, total_leave, remaining_leave)
            )

    conn.commit()
    conn.close()

    print("Database created successfully.")
    print("Employees and leave records imported from Excel.")


def get_leave_balance(emp_id):
    conn = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    )
    cursor = conn.cursor()

    cursor.execute(
        "SELECT remaining_leave FROM leave_balance WHERE emp_id = ?",
        (emp_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None


def count_employees(department):
    conn = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    )
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM employees WHERE department = ?",
        (department,)
    )

    result = cursor.fetchone()[0]
    conn.close()

    return result


if __name__ == "__main__":
    create_database()
    print("HR-204 leave balance:", get_leave_balance(204))
    print("HR department employees:", count_employees("HR"))
