
from pathlib import Path
import pymupdf
from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


# 1. Company Policy PDF
def create_company_policy():
    pdf = pymupdf.open()

    pages = [
        (
            "Working Hours and Leave Policy\n\n"
            "Employees work from 9 AM to 6 PM, Monday to Friday. "
            "Employees should arrive on time and record their attendance "
            "using the approved attendance system.\n\n"
            "Employees receive 22 annual leave days per year. "
            "Leave requests require manager approval before the leave "
            "begins. Employees should submit planned leave requests "
            "in advance. Unused leave days follow the company's "
            "annual carry-forward policy."
        ),
        (
            "Attendance and Remote Work Policy\n\n"
            "Employees must record daily attendance. Late arrivals "
            "must be reported to the manager. Any attendance correction "
            "must be submitted through the approved HR process.\n\n"
            "Employees may work remotely with manager approval. "
            "Remote employees must remain available during normal "
            "working hours and protect confidential company information. "
            "Managers are responsible for reviewing remote work requests."
        )
    ]

    for content in pages:
        page = pdf.new_page()
        page.insert_text(
            (60, 60),
            "Company Policy Manual",
            fontsize=18
        )
        page.insert_textbox(
            pymupdf.Rect(60, 100, 540, 750),
            content,
            fontsize=11
        )

    pdf.save(DATA_DIR / "company_policy.pdf")
    pdf.close()


# 2. IT Security PDF with one scanned page
def create_security_policy():
    pdf = pymupdf.open()

    page = pdf.new_page()
    page.insert_text(
        (60, 60),
        "IT Security Policy",
        fontsize=18
    )
    page.insert_textbox(
        pymupdf.Rect(60, 100, 540, 750),
        (
            "Password Policy\n\n"
            "Passwords must contain at least 12 characters. "
            "Employees must use strong and unique passwords. "
            "Multi-factor authentication is mandatory for company "
            "systems. Passwords must never be shared with colleagues "
            "or external parties."
        ),
        fontsize=11
    )

    # Create scanned-style page for OCR testing
    scan_image = Image.new("RGB", (1200, 1600), "white")
    draw = ImageDraw.Draw(scan_image)

    draw.text(
        (100, 100),
        "DATA SECURITY POLICY",
        fill="black"
    )
    draw.text(
        (100, 200),
        "Employees must never share their passwords.",
        fill="black"
    )
    draw.text(
        (100, 270),
        "Confidential company data must be protected.",
        fill="black"
    )
    draw.text(
        (100, 340),
        "Report security incidents immediately to IT.",
        fill="black"
    )
    draw.text(
        (100, 410),
        "Only authorized employees may access company systems.",
        fill="black"
    )

    image_path = DATA_DIR / "scanned_security_page.png"
    scan_image.save(image_path)

    page = pdf.new_page()
    page.insert_image(
        pymupdf.Rect(0, 0, 595, 842),
        filename=str(image_path)
    )

    pdf.save(DATA_DIR / "it_security_policy.pdf")
    pdf.close()


# 3. Employee Handbook DOCX
def create_employee_handbook():
    doc = Document()

    doc.add_heading("Employee Handbook", 0)

    doc.add_heading("Code of Conduct", level=1)
    doc.add_paragraph(
        "Employees must maintain professional conduct and respect "
        "colleagues and company policies. Employees should communicate "
        "professionally, avoid conflicts of interest, protect company "
        "property, and follow all applicable workplace rules."
    )

    doc.add_heading("Workplace Safety", level=1)
    doc.add_paragraph(
        "Employees must follow workplace safety procedures and report "
        "hazards to their supervisors. Emergency exits must remain "
        "clear. Workplace accidents and unsafe conditions must be "
        "reported to the appropriate department immediately."
    )

    doc.add_heading("Employee Benefits", level=1)
    doc.add_paragraph(
        "Eligible employees receive health insurance and paid leave "
        "according to company policy. Employees can contact the HR "
        "department for information about benefits, eligibility, "
        "enrollment, and policy questions."
    )

    doc.save(DATA_DIR / "employee_handbook.docx")


# 4. Excel workbook with two sheets and 71 records per sheet
def create_employee_excel():
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "Employees"

    ws1.append([
        "emp_id",
        "name",
        "department",
        "role"
    ])

    departments = [
        "IT",
        "HR",
        "Finance",
        "Sales",
        "Operations",
        "Marketing",
        "Engineering"
    ]

    # Preserve the original three sample employees
    employees = [
        [101, "John", "IT", "employee"],
        [102, "Sarah", "HR", "hr"],
        [103, "David", "Finance", "employee"]
    ]

    for emp_id in range(104, 172):
        department = departments[(emp_id - 104) % len(departments)]
        employees.append([
            emp_id,
            f"Employee_{emp_id}",
            department,
            "employee"
        ])

    for employee in employees:
        ws1.append(employee)

    ws2 = wb.create_sheet("LeaveData")

    ws2.append([
        "emp_id",
        "annual_leave",
        "remaining_days"
    ])

    for emp_id in range(101, 172):
        annual_leave = 20
        remaining_days = 5 + ((emp_id * 7) % 16)

        # Preserve original sample balances
        if emp_id == 101:
            remaining_days = 15
        elif emp_id == 102:
            remaining_days = 18
        elif emp_id == 103:
            remaining_days = 12

        ws2.append([
            emp_id,
            annual_leave,
            remaining_days
        ])

    wb.save(DATA_DIR / "employee_data.xlsx")


if __name__ == "__main__":
    create_company_policy()
    create_security_policy()
    create_employee_handbook()
    create_employee_excel()

    print("Sample documents generated successfully!")

    for file in DATA_DIR.iterdir():
        if file.is_file():
            print(
                f"{file.name} - {file.stat().st_size} bytes"
            )
