
import sqlite3
import csv
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = Path(__file__).resolve().parent / "mock_postgres.db"


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            salary REAL NOT NULL
        )
    """)

    # Create leaves table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leaves (
            emp_id INTEGER PRIMARY KEY,
            leave_type TEXT,
            total_days INTEGER,
            used_days INTEGER,
            remaining_days INTEGER,
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    # Create payslips table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payslips (
            emp_id INTEGER,
            month TEXT,
            basic_salary REAL,
            deductions REAL,
            net_salary REAL,
            PRIMARY KEY (emp_id, month),
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    # Load employees from CSV
    employees_file = DATA_DIR / "employees.csv"

    with open(employees_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            cursor.execute("""
                INSERT OR REPLACE INTO employees
                (emp_id, name, department, salary)
                VALUES (?, ?, ?, ?)
            """, (
                int(row["emp_id"]),
                row["name"],
                row["department"],
                float(row["salary"])
            ))

    # Load leave records from CSV
    leaves_file = DATA_DIR / "leaves.csv"

    with open(leaves_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            total_days = int(row["total_days"])
            used_days = int(row["used_days"])
            remaining_days = total_days - used_days

            cursor.execute("""
                INSERT OR REPLACE INTO leaves
                (emp_id, leave_type, total_days, used_days, remaining_days)
                VALUES (?, ?, ?, ?, ?)
            """, (
                int(row["emp_id"]),
                row["leave_type"],
                total_days,
                used_days,
                remaining_days
            ))

    # Generate sample payslips for October and November 2026
    cursor.execute("SELECT emp_id, salary FROM employees")
    employee_records = cursor.fetchall()

    for emp_id, salary in employee_records:
        for month in ["2026-10", "2026-11"]:
            deductions = round(salary * 0.10, 2)
            net_salary = round(salary - deductions, 2)

            cursor.execute("""
                INSERT OR REPLACE INTO payslips
                (emp_id, month, basic_salary, deductions, net_salary)
                VALUES (?, ?, ?, ?, ?)
            """, (emp_id, month, salary, deductions, net_salary))

    conn.commit()

    # Display database summary
    print("=" * 55)
    print("TASK 2 - MOCK POSTGRESQL DATABASE")
    print("=" * 55)

    for table in ["employees", "leaves", "payslips"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table.capitalize()} records: {count}")

    print("\nDatabase created successfully!")
    print(f"Database location: {DB_PATH}")

    conn.close()


if __name__ == "__main__":
    create_database()
