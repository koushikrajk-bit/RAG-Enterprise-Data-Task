
import sqlite3

db_path = "../day3/task2_mock_sql/mock_postgres.db"

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

tables = cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("DATABASE TABLES:", tables)

for table in tables:
    table_name = table[0]

    print("\n" + "=" * 60)
    print("TABLE:", table_name)

    columns = cursor.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    print("COLUMNS:")
    for column in columns:
        print(column)

    rows = cursor.execute(
        f"SELECT * FROM {table_name} LIMIT 5"
    ).fetchall()

    print("SAMPLE RECORDS:")
    for row in rows:
        print(row)

connection.close()
