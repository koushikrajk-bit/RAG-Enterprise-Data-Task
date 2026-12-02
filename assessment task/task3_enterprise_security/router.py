
from database import get_leave_balance, count_employees


def route_question(question, role="employee"):
    question_lower = question.lower()

    policy_words = ["policy", "working hours", "security", "handbook"]
    data_words = ["leave balance", "how many employees", "employee count"]
    mixed_words = ["leave policy and balance", "policy and employee count"]

    if any(word in question_lower for word in mixed_words):
        route = "BOTH"
    elif any(word in question_lower for word in data_words):
        route = "SQL"
    elif any(word in question_lower for word in policy_words):
        route = "RAG"
    else:
        route = "UNKNOWN"

    # HR-only access to employee data
    if route == "SQL" and role != "hr":
        return "ACCESS DENIED: HR role required."

    if route == "BOTH" and role != "hr":
        return "ACCESS DENIED: HR role required."

    if route == "RAG":
        return "Routed to RAG document search."

    if route == "SQL":
        if "leave balance" in question_lower:
            return f"SQL result: HR-204 has {get_leave_balance(204)} leave days remaining."

        if "employee" in question_lower:
            return f"SQL result: HR department has {count_employees('HR')} employees."

    if route == "BOTH":
        return (
            "RAG: Searching company leave policy. "
            f"SQL: HR-204 has {get_leave_balance(204)} leave days remaining."
        )

    return "Unable to identify the correct route."


if __name__ == "__main__":
    questions = [
        ("What is the company working hours policy?", "employee"),
        ("Explain the security policy.", "employee"),
        ("What is the leave balance for HR-204?", "hr"),
        ("How many employees are in HR?", "hr"),
        ("Show the leave policy and balance for HR-204.", "hr"),
        ("What is the leave policy and balance for HR-204?", "employee"),
    ]

    for question, role in questions:
        print(f"\nQuestion: {question}")
        print(f"Role: {role}")
        print("Result:", route_question(question, role))
