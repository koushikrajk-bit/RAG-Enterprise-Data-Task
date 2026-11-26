
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

policies = {
    "hr_policy.pdf": {
        "title": "HUMAN RESOURCES POLICY",
        "topics": [
            ("Working Hours", "Employees work from 9 AM to 6 PM, Monday to Friday. Employees should follow their assigned schedules and communicate attendance concerns to their managers."),
            ("Attendance", "All employees must record attendance every working day. Managers review attendance records and resolve missing or incorrect entries."),
            ("Performance", "Employee performance is reviewed annually. Reviews consider work quality, teamwork, responsibilities, and achievement of agreed objectives."),
            ("Remote Work", "Remote work requires manager approval. Employees working remotely must remain available during agreed working hours and protect company information."),
            ("Employee Conduct", "Employees must behave professionally, respect colleagues, and follow company policies in the workplace."),
            ("Training", "Employees may participate in approved training programs to improve their professional and technical skills.")
        ]
    },
    "leave_policy.pdf": {
        "title": "EMPLOYEE LEAVE POLICY",
        "topics": [
            ("Annual Leave", "Employees receive 20 days of annual leave per year. Leave balances are maintained in the employee records system."),
            ("Sick Leave", "Employees may request sick leave when unwell. They should notify their manager as early as reasonably possible."),
            ("Leave Approval", "Employees must obtain manager approval before taking planned leave. Requests should be submitted in advance."),
            ("Carry Forward", "Unused leave is handled according to company policy. Employees should review their available balance before submitting requests."),
            ("Public Holidays", "The company observes designated public holidays. Holiday schedules are communicated to employees."),
            ("Leave Records", "Employees should review their leave records and report discrepancies to the HR department.")
        ]
    },
    "it_security_policy.pdf": {
        "title": "IT SECURITY POLICY",
        "topics": [
            ("Passwords", "Employees must use strong passwords and never share their credentials with another person."),
            ("Multi-Factor Authentication", "MFA must be enabled for company accounts. Employees should protect their authentication devices."),
            ("Data Protection", "Confidential company information must not be shared externally without authorization."),
            ("Incident Reporting", "Security incidents must be reported immediately to IT support. Employees should provide relevant details."),
            ("Software Installation", "Only approved software may be installed on company devices. Installation requests must be reviewed by IT."),
            ("Device Security", "Company devices must be protected with screen locks and updated security software.")
        ]
    }
}

for filename, policy in policies.items():
    path = DATA_DIR / filename
    pdf = canvas.Canvas(str(path), pagesize=A4)

    for section_number in range(1, 61):
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, 800, policy["title"])

        topic, description = policy["topics"][
            (section_number - 1) % len(policy["topics"])
        ]

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, 755, f"{section_number}. {topic}")

        pdf.setFont("Helvetica", 10)
        y = 725

        paragraph = (
            f"{description} "
            f"This section explains company requirements, "
            f"employee responsibilities, compliance procedures, "
            f"and the importance of following the {topic.lower()} policy. "
        ) * 3

        words = paragraph.split()
        line = ""

        for word in words:
            if len(line) + len(word) > 90:
                pdf.drawString(50, y, line)
                y -= 18
                line = ""

            line += word + " "

        if line:
            pdf.drawString(50, y, line)

        pdf.showPage()

    pdf.save()
    print(f"Created: {path} - 60 pages")

print("\nAll 3 expanded policy PDFs created.")
