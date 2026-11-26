
import os
import re
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# Load credentials from Day 2 root .env
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


# Three predefined, read-only SQL templates
SQL_TEMPLATES = {
    "orders_by_customer": """
        SELECT order_id, customer_name, product, amount, status
        FROM orders
        WHERE customer_name = %s
        ORDER BY order_id
    """,
    "order_by_id": """
        SELECT order_id, customer_name, product, amount, status
        FROM orders
        WHERE order_id = %s
    """,
    "orders_by_status": """
        SELECT order_id, customer_name, product, amount, status
        FROM orders
        WHERE status = %s
        ORDER BY order_id
    """
}


def validate_input(value, expected_type):
    """Validate input types and reject SQL-like input."""

    if type(value) is not expected_type:
        raise ValueError(
            f"Invalid input type. Expected {expected_type.__name__}."
        )

    if isinstance(value, str):
        if not value.strip() or len(value) > 100:
            raise ValueError("Invalid text input.")

        dangerous_pattern = (
            r"\b(drop|delete|insert|update|alter|truncate|"
            r"create|grant|revoke|union|select|exec|execute)\b"
            r"|;|--|/\*|\*/"
        )

        if re.search(dangerous_pattern, value, re.IGNORECASE):
            raise ValueError("Unsafe input rejected.")

    if isinstance(value, int) and value <= 0:
        raise ValueError("ID must be a positive integer.")

    return value


def get_connection():
    """Connect using the dedicated read-only PostgreSQL user."""

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10
    )


def execute_template(template_name, value):
    """Execute only an approved, parameterized SQL template."""

    if template_name not in SQL_TEMPLATES:
        raise ValueError("Query template not allowed.")

    if template_name == "order_by_id":
        validated_value = validate_input(value, int)
    else:
        validated_value = validate_input(value, str)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                SQL_TEMPLATES[template_name],
                (validated_value,)
            )
            return cursor.fetchall()
    finally:
        connection.close()


if __name__ == "__main__":

    print("=" * 60)
    print("TASK 3 - SAFE SQL TEMPLATES")
    print("=" * 60)

    try:
        print("\n1. Orders by customer: John")
        print(execute_template("orders_by_customer", "John"))

        print("\n2. Order by ID: 2")
        print(execute_template("order_by_id", 2))

        print("\n3. Orders by status: Shipped")
        print(execute_template("orders_by_status", "Shipped"))

        print("\n4. SQL injection test")
        try:
            execute_template(
                "orders_by_customer",
                "drop the orders table"
            )
        except ValueError as error:
            print("Injection blocked:", error)

    except Exception as error:
        print("SQL template test failed:", error)
