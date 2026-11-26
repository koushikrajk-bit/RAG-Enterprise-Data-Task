
from pathlib import Path
from reportlab.pdfgen import canvas
from docx import Document
from openpyxl import Workbook

DATA = Path("data")
DATA.mkdir(exist_ok=True)

# 1. Create policy.pdf
pdf = canvas.Canvas(str(DATA / "policy.pdf"))
pdf.setFont("Helvetica", 12)

pdf.drawString(50, 780, "Company Policy")
pdf.drawString(50, 740, "Leave Policy")
pdf.drawString(50, 710, "Employees receive 20 days of annual leave.")
pdf.drawString(50, 680, "Leave requests must be approved by managers.")
pdf.drawString(50, 650, "Unused leave follows company policy.")

pdf.showPage()
pdf.save()

# 2. Create leave.docx
doc = Document()
doc.add_heading("Employee Leave Handbook", 0)

doc.add_heading("Annual Leave", level=1)
doc.add_paragraph("Employees receive 20 days of annual leave.")

doc.add_heading("Sick Leave", level=1)
doc.add_paragraph("Employees can request sick leave with proper documentation.")

doc.add_heading("Leave Approval", level=1)
doc.add_paragraph("Managers must approve employee leave requests.")

doc.save(DATA / "leave.docx")

# 3. Create new.xlsx
wb = Workbook()
ws = wb.active
ws.title = "Employee Leave"

ws.append(["Employee ID", "Name", "Leave Balance"])
ws.append([101, "John", 15])
ws.append([102, "Sarah", 12])
ws.append([103, "David", 18])
ws.append([104, "Mary", 10])

wb.save(DATA / "new.xlsx")

print("Sample documents created successfully!")
print("1. policy.pdf")
print("2. leave.docx")
print("3. new.xlsx")
