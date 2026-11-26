
from pathlib import Path
from docx import Document
from openpyxl import Workbook
import pandas as pd
import json
import time

# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

DOCX_PATH = DATA_DIR / "employee_handbook.docx"
EXCEL_PATH = DATA_DIR / "company_data.xlsx"


# --------------------------------------------------
# SAMPLE FILE GENERATION
# --------------------------------------------------

def create_sample_docx():

    doc = Document()

    doc.add_heading("Employee Handbook", 0)

    doc.add_heading("Working Hours", level=1)
    doc.add_paragraph(
        "Employees work from 9 AM to 6 PM, Monday to Friday."
    )

    doc.add_heading("Leave Policy", level=1)
    doc.add_paragraph(
        "Employees receive 18 days of paid leave every year."
    )

    doc.add_heading("Employee Details", level=1)

    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"

    headers = ["Employee ID", "Name", "Department"]

    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header

    employees = [
        [101, "Arun", "IT"],
        [102, "Priya", "HR"],
        [103, "Rahul", "Finance"],
    ]

    for employee in employees:
        cells = table.add_row().cells

        for index, value in enumerate(employee):
            cells[index].text = str(value)

    doc.save(DOCX_PATH)


def create_sample_excel():

    workbook = Workbook()

    sheet1 = workbook.active
    sheet1.title = "Employees"

    sheet1.append(["Employee ID", "Name", "Department", "Salary"])
    sheet1.append([101, "Arun", "IT", 35000])
    sheet1.append([102, "Priya", "HR", 40000])
    sheet1.append([103, "Rahul", "Finance", 45000])

    sheet2 = workbook.create_sheet("Products")

    sheet2.append(["Product ID", "Product Name", "Price"])
    sheet2.append([201, "Laptop", 75000])
    sheet2.append([202, "Monitor", 18000])
    sheet2.append([203, "Keyboard", 2500])

    workbook.save(EXCEL_PATH)


# --------------------------------------------------
# DOCX PARSING
# --------------------------------------------------

def parse_docx(file_path):

    start_time = time.time()

    document = Document(file_path)

    print("\n" + "=" * 50)
    print("DOCX PARSING")
    print("=" * 50)

    headings = []

    for paragraph in document.paragraphs:

        if paragraph.style.name.startswith("Heading") or (
            paragraph.style.name == "Title"
        ):
            if paragraph.text.strip():
                headings.append(paragraph.text.strip())

    print("\nDOCUMENT HEADINGS:")

    for heading in headings:
        print("-", heading)

    table_data = []
    rag_text = []

    for table_number, table in enumerate(document.tables, start=1):

        print(f"\nTABLE {table_number}:")

        headers = [
            cell.text.strip()
            for cell in table.rows[0].cells
        ] if table.rows else []

        records = []

        # Convert every table row into a dictionary
        for row in table.rows[1:]:

            values = [
                cell.text.strip() if cell.text else ""
                for cell in row.cells
            ]

            record = {}

            for index, header in enumerate(headers):

                value = values[index] if index < len(values) else ""

                if not header:
                    continue

                record[header] = value

            records.append(record)

            # RAG-ready sentence
            sentence_parts = [
                f"{key}: {value}"
                for key, value in record.items()
                if value
            ]

            if sentence_parts:
                rag_text.append(
                    "Employee record: " + ", ".join(sentence_parts)
                )

        table_data.append(records)

        for row in table.rows:
            print([cell.text.strip() for cell in row.cells])

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            rag_text.append(paragraph.text.strip())

    elapsed = round(time.time() - start_time, 3)

    result = {
        "source": file_path.name,
        "headings": headings,
        "tables": table_data,
        "rag_text": rag_text,
        "time_seconds": elapsed
    }

    print("\nDOCX EXTRACTION TIME:", elapsed, "seconds")

    return result


# --------------------------------------------------
# EXCEL PARSING
# --------------------------------------------------

def parse_excel(file_path):

    start_time = time.time()

    print("\n" + "=" * 50)
    print("EXCEL PARSING")
    print("=" * 50)

    sheets = pd.read_excel(
        file_path,
        sheet_name=None,
        engine="openpyxl"
    )

    sheet_results = {}
    rag_text = []

    for sheet_name, dataframe in sheets.items():

        print(f"\nSHEET: {sheet_name}")
        print("Shape:", dataframe.shape)

        records = []

        # Handle empty cells safely
        dataframe = dataframe.fillna("")

        for row_number, row in dataframe.iterrows():

            record = {
                str(column): (
                    str(value).strip()
                    if value != ""
                    else ""
                )
                for column, value in row.items()
            }

            records.append(record)

            sentence_parts = [
                f"{key}: {value}"
                for key, value in record.items()
                if value
            ]

            if sentence_parts:
                rag_text.append(
                    f"{sheet_name} record: "
                    + ", ".join(sentence_parts)
                )

        sheet_results[sheet_name] = {
            "shape": list(dataframe.shape),
            "records": records
        }

    elapsed = round(time.time() - start_time, 3)

    print("\nEXCEL EXTRACTION TIME:", elapsed, "seconds")

    return {
        "source": file_path.name,
        "sheets": sheet_results,
        "rag_text": rag_text,
        "time_seconds": elapsed
    }


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("=" * 55)
    print("TASK 3 - DOCX AND EXCEL PARSING")
    print("=" * 55)

    # Generate sample files if missing
    if not DOCX_PATH.exists():
        create_sample_docx()

    if not EXCEL_PATH.exists():
        create_sample_excel()

    # Parse DOCX
    docx_result = parse_docx(DOCX_PATH)

    # Parse Excel
    excel_result = parse_excel(EXCEL_PATH)

    # Save JSON output
    output = {
        "docx": docx_result,
        "excel": excel_result
    }

    json_path = OUTPUT_DIR / "parsed_documents.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    # Save RAG-ready text
    rag_lines = (
        docx_result["rag_text"]
        + excel_result["rag_text"]
    )

    rag_path = OUTPUT_DIR / "rag_ready_text.txt"

    rag_path.write_text(
        "\n".join(rag_lines),
        encoding="utf-8"
    )

    # Extraction summary
    print("\n" + "=" * 55)
    print("EXTRACTION SUMMARY")
    print("=" * 55)

    print("\nFile Type | Items Extracted | Time (seconds)")
    print("-" * 55)

    print(
        f"DOCX      | "
        f"{len(docx_result['rag_text'])} text items | "
        f"{docx_result['time_seconds']}"
    )

    excel_items = sum(
        len(sheet["records"])
        for sheet in excel_result["sheets"].values()
    )

    print(
        f"Excel     | "
        f"{excel_items} rows | "
        f"{excel_result['time_seconds']}"
    )

    print("\nOUTPUT FILES:")
    print(json_path)
    print(rag_path)

    print("\nTASK 3 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
