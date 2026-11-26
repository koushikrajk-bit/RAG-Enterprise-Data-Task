
import sqlite3
import re
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "mock_postgres.db"


def get_connection():
    """Open database in read-only mode."""
    db_uri = f"file:{DB_PATH.as_posix()}?mode=ro"
    return sqlite3.connect(db_uri, uri=True)


def get_leave_balance(emp_id):
    """Get an employee's remaining leave balance."""

    if not isinstance(emp_id, int) or emp_id <= 0:
        return {"error": "Invalid employee ID"}

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT e.emp_id, e.name, l.leave_type,
               l.total_days, l.used_days, l.remaining_days
        FROM employees e
        JOIN leaves l ON e.emp_id = l.emp_id
        WHERE e.emp_id = ?
    """, (emp_id,))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return {"error": "Employee or leave record not found"}

    return {
        "emp_id": result[0],
        "name": result[1],
        "leave_type": result[2],
        "total_days": result[3],
        "used_days": result[4],
        "remaining_days": result[5]
    }


def get_payslip(emp_id, month):
    """Get an employee's payslip for a specific month."""

    if not isinstance(emp_id, int) or emp_id <= 0:
        return {"error": "Invalid employee ID"}

    if not isinstance(month, str) or not re.fullmatch(r"\d{4}-\d{2}", month):
        return {"error": "Month must use YYYY-MM format"}

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT e.name, p.emp_id, p.month,
               p.basic_salary, p.deductions, p.net_salary
        FROM payslips p
        JOIN employees e ON p.emp_id = e.emp_id
        WHERE p.emp_id = ? AND p.month = ?
    """, (emp_id, month))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return {"error": "Payslip not found"}

    return {
        "name": result[0],
        "emp_id": result[1],
        "month": result[2],
        "basic_salary": result[3],
        "deductions": result[4],
        "net_salary": result[5]
    }


def count_employees(department):
    """Count employees in a department."""

    if not isinstance(department, str) or not department.strip():
        return {"error": "Department name is required"}

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM employees
        WHERE LOWER(department) = LOWER(?)
    """, (department.strip(),))

    count = cursor.fetchone()[0]
    conn.close()

    return {
        "department": department.strip(),
        "employee_count": count
    }


if __name__ == "__main__":
    print("=" * 55)
    print("TASK 2 - SAFE SQL TOOL TESTING")
    print("=" * 55)

    print("\n1. Leave Balance:")
    print(get_leave_balance(101))

    print("\n2. Payslip:")
    print(get_payslip(102, "2026-11"))

    print("\n3. Employee Count:")
    print(count_employees("IT"))
