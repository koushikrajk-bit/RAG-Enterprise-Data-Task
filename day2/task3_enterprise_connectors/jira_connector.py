
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

# Load .env from the Day 2 project root
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

PROJECT_KEY = "KAN"


def get_jira_issues():
    """Retrieve the 10 most recently created Jira issues."""

    if not all([JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        raise ValueError("Jira credentials are missing from the .env file.")

    url = f"{JIRA_BASE_URL.rstrip('/')}/rest/api/3/search/jql"

    payload = {
        "jql": f"project = {PROJECT_KEY} ORDER BY created DESC",
        "maxResults": 10,
        "fields": ["summary", "status", "priority", "assignee"]
    }

    response = requests.post(
        url,
        json=payload,
        auth=HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN),
        headers={"Accept": "application/json"},
        timeout=30
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Jira API error {response.status_code}: {response.text}"
        )

    return response.json().get("issues", [])


if __name__ == "__main__":
    print("=" * 60)
    print("TASK 3 - JIRA ENTERPRISE CONNECTOR")
    print("=" * 60)

    try:
        issues = get_jira_issues()

        print(f"\nTotal issues retrieved: {len(issues)}\n")

        for number, issue in enumerate(issues, start=1):
            fields = issue.get("fields", {})

            summary = fields.get("summary", "No summary")
            status = fields.get("status") or {}
            priority = fields.get("priority") or {}
            assignee = fields.get("assignee") or {}

            print(f"{number}. Issue: {issue.get('key')}")
            print(f"   Summary: {summary}")
            print(f"   Status: {status.get('name', 'Unassigned')}")
            print(f"   Priority: {priority.get('name', 'Not set')}")
            print(f"   Assignee: {assignee.get('displayName', 'Unassigned')}")
            print("-" * 60)

    except Exception as error:
        print(f"Connector failed: {error}")
