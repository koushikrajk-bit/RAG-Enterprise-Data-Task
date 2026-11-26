
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

names = [
    "John", "Sarah", "David", "Emma", "Alex",
    "Priya", "Michael", "Anita", "Robert", "Kavya"
]

departments = ["IT", "HR", "Finance", "Sales", "Operations"]

employees = []
leaves = []

for i in range(210):
    emp_id = 101 + i
    name = names[i % len(names)]
    department = departments[i % len(departments)]
    salary = 45000 + (i % 20) * 2500

    employees.append([
        emp_id, name, department, salary
    ])

    total_days = 20
    used_days = i % 13

    leaves.append([
        emp_id,
        "Annual",
        total_days,
        used_days,
        total_days - used_days
    ])

employee_df = pd.DataFrame(
    employees,
    columns=["emp_id", "name", "department", "salary"]
)

leave_df = pd.DataFrame(
    leaves,
    columns=[
        "emp_id", "leave_type", "total_days",
        "used_days", "remaining_days"
    ]
)

employee_df.to_csv(DATA_DIR / "employees.csv", index=False)
leave_df.to_csv(DATA_DIR / "leaves.csv", index=False)

print("Employees CSV records:", len(employee_df))
print("Leaves CSV records:", len(leave_df))
print("Total CSV records:", len(employee_df) + len(leave_df))
