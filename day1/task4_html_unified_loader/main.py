
from pathlib import Path
import json
import time

import pymupdf
import pandas as pd
import requests

from docx import Document
from bs4 import BeautifulSoup


# --------------------------------------------------
# FOLDER PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# TASK 1: PDF PARSER
# --------------------------------------------------

def parse_pdf(path):
    records = []

    pdf = pymupdf.open(path)

    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text("text").strip()

        records.append({
            "text": text,
            "source": Path(path).name,
            "page_or_section": f"Page {page_number}"
        })

    pdf.close()
    return records


# --------------------------------------------------
# TASK 2: DOCX PARSER
# --------------------------------------------------

def parse_docx(path):
    records = []
    document = Document(path)

    # Extract paragraphs
    for index, paragraph in enumerate(document.paragraphs, start=1):
        text = paragraph.text.strip()

        if text:
            records.append({
                "text": text,
                "source": Path(path).name,
                "page_or_section": f"Paragraph {index}"
            })

    # Extract tables
    for table_number, table in enumerate(document.tables, start=1):
        if not table.rows:
            continue

        headers = [
            cell.text.strip() or f"Column_{i + 1}"
            for i, cell in enumerate(table.rows[0].cells)
        ]

        # Convert table rows into dictionaries
        for row_number, row in enumerate(table.rows[1:], start=1):
            values = [
                cell.text.strip()
                for cell in row.cells
            ]

            row_data = {}

            for i, header in enumerate(headers):
                value = values[i] if i < len(values) else ""
                row_data[header] = value

            # Ignore completely empty rows
            if any(value.strip() for value in values):
                text = " | ".join(
                    f"{key}: {value}"
                    for key, value in row_data.items()
                )

                records.append({
                    "text": text,
                    "source": Path(path).name,
                    "page_or_section": (
                        f"Table {table_number}, Row {row_number}"
                    )
                })

    return records


# --------------------------------------------------
# TASK 3: EXCEL PARSER
# --------------------------------------------------

def parse_excel(path):
    records = []

    all_sheets = pd.read_excel(
        path,
        sheet_name=None,
        engine="openpyxl"
    )

    for sheet_name, dataframe in all_sheets.items():

        # Replace empty cells safely
        dataframe = dataframe.fillna("")

        for row_number, row in dataframe.iterrows():

            row_parts = []

            for column_name, value in row.items():
                value = str(value).strip()

                if value:
                    row_parts.append(
                        f"{column_name}: {value}"
                    )

            if row_parts:
                records.append({
                    "text": " | ".join(row_parts),
                    "source": Path(path).name,
                    "page_or_section": (
                        f"Sheet {sheet_name}, "
                        f"Row {row_number + 2}"
                    )
                })

    return records


# --------------------------------------------------
# TASK 4: HTML PARSER
# --------------------------------------------------

def parse_html(path):
    with open(path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "html.parser")

    # Remove unwanted HTML elements
    for element in soup.select(
        "nav, script, style, footer, header, noscript"
    ):
        element.decompose()

    text = soup.get_text(
        separator="\n",
        strip=True
    )

    return [{
        "text": text,
        "source": Path(path).name,
        "page_or_section": "HTML Content"
    }] if text else []


# --------------------------------------------------
# OPTIONAL: FETCH AND PARSE A WEB PAGE
# --------------------------------------------------

def fetch_web_page(url):
    response = requests.get(
        url,
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for element in soup.select(
        "nav, script, style, footer, header, noscript"
    ):
        element.decompose()

    text = soup.get_text(
        separator="\n",
        strip=True
    )

    return {
        "text": text,
        "source": url,
        "page_or_section": "Web Page"
    }


# --------------------------------------------------
# UNIFIED DOCUMENT LOADER
# --------------------------------------------------

def load_document(path):
    path = Path(path)

    # Check file extension first
    extension = path.suffix.lower()

    supported_extensions = [
        ".pdf",
        ".docx",
        ".xlsx",
        ".html"
    ]

    if extension not in supported_extensions:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {supported_extensions}"
        )

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    if extension == ".pdf":
        records = parse_pdf(path)

    elif extension == ".docx":
        records = parse_docx(path)

    elif extension == ".xlsx":
        records = parse_excel(path)

    elif extension == ".html":
        records = parse_html(path)

    return records


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("=" * 60)
    print("TASK 4 - HTML PARSING AND UNIFIED DOCUMENT LOADER")
    print("=" * 60)

    # HTML sample path
    html_path = DATA_DIR / "company_knowledge.html"

    # Create sample HTML if it does not exist
    if not html_path.exists():

        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Company Knowledge Base</title>
        </head>
        <body>
            <nav>
                Home | About | Contact
            </nav>

            <main>
                <h1>Company Knowledge Base</h1>

                <h2>Working Hours</h2>
                <p>
                    Employees should work from 9 AM to 6 PM,
                    Monday to Friday.
                </p>

                <h2>Leave Policy</h2>
                <p>
                    Employees receive 18 days of paid leave
                    every year.
                </p>

                <h2>IT Support</h2>
                <p>
                    Contact the IT support team for technical
                    assistance.
                </p>
            </main>

            <script>
                console.log("This should not be extracted");
            </script>

            <footer>
                Company Footer
            </footer>
        </body>
        </html>
        """

        html_path.write_text(
            sample_html,
            encoding="utf-8"
        )

    # Use the actual sample files from Tasks 1 and 3
    test_files = [
        BASE_DIR.parent
        / "task1_digital_pdf"
        / "data"
        / "company_policy.pdf",

        BASE_DIR.parent
        / "task3_docx_excel"
        / "data"
        / "employee_handbook.docx",

        BASE_DIR.parent
        / "task3_docx_excel"
        / "data"
        / "company_data.xlsx",

        html_path
    ]

    all_records = []
    summary = []

    # Load each document
    for file_path in test_files:

        if not file_path.exists():
            print(
                f"\nSkipping missing file: {file_path.name}"
            )
            continue

        print(f"\nLoading: {file_path.name}")

        start_time = time.time()

        try:
            records = load_document(file_path)

            elapsed = time.time() - start_time

            print(f"Items extracted: {len(records)}")
            print(f"Time: {elapsed:.3f} seconds")

            all_records.extend(records)

            summary.append({
                "file_type": file_path.suffix.upper(),
                "file_name": file_path.name,
                "items_extracted": len(records),
                "time_seconds": round(elapsed, 3)
            })

        except Exception as error:
            print(f"Error loading {file_path.name}: {error}")

    # --------------------------------------------------
    # UNSUPPORTED FILE TEST
    # --------------------------------------------------

    print("\nUNSUPPORTED FILE TEST")

    unsupported_path = DATA_DIR / "sample.txt"

    unsupported_path.write_text(
        "Unsupported test file",
        encoding="utf-8"
    )

    try:
        load_document(unsupported_path)

    except ValueError as error:
        print("Expected error:", error)

    finally:
        unsupported_path.unlink(missing_ok=True)

    # --------------------------------------------------
    # SAVE EXTRACTED DATA
    # --------------------------------------------------

    json_output = OUTPUT_DIR / "unified_extracted_data.json"

    with open(json_output, "w", encoding="utf-8") as file:
        json.dump(
            all_records,
            file,
            indent=4,
            ensure_ascii=False
        )

    # --------------------------------------------------
    # SAVE EXTRACTION SUMMARY
    # --------------------------------------------------

    summary_output = OUTPUT_DIR / "extraction_summary.json"

    with open(summary_output, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    # --------------------------------------------------
    # PRINT SUMMARY TABLE
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("UNIFIED EXTRACTION SUMMARY")
    print("=" * 60)

    print(
        f"{'File Type':<12}"
        f"{'Items Extracted':<20}"
        f"{'Time (seconds)':<15}"
    )

    print("-" * 47)

    for item in summary:
        print(
            f"{item['file_type']:<12}"
            f"{item['items_extracted']:<20}"
            f"{item['time_seconds']:<15}"
        )

    print("-" * 47)

    print(f"\nTotal extracted items: {len(all_records)}")

    print("\nOUTPUT FILES:")
    print(json_output)
    print(summary_output)

    print("\nTASK 4 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
