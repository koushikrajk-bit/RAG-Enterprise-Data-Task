
from pathlib import Path
from datetime import datetime, timezone

import pymupdf
import pytesseract
from PIL import Image
from docx import Document
from openpyxl import load_workbook
from io import BytesIO


def load_document(path):
    """
    Load PDF, DOCX, or Excel documents.

    Returns:
        List of dictionaries containing:
        text, source, page_or_section
    """

    path = Path(path)
    extension = path.suffix.lower()
    results = []

    # PDF processing with OCR fallback
    if extension == ".pdf":
        pdf = pymupdf.open(path)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text().strip()

            # OCR fallback for scanned pages
            if not text:
                pix = page.get_pixmap(dpi=250)
                image_bytes = pix.tobytes("png")
                image = Image.open(BytesIO(image_bytes))
                text = pytesseract.image_to_string(image).strip()

                extraction_method = "OCR"
            else:
                extraction_method = "Text extraction"

            if text:
                results.append({
                    "text": text,
                    "source": path.name,
                    "page_or_section": f"Page {page_number}",
                    "extraction_method": extraction_method
                })

        pdf.close()

    # DOCX processing
    elif extension == ".docx":
        doc = Document(path)
        current_section = "General"

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                current_section = text
                continue

            results.append({
                "text": text,
                "source": path.name,
                "page_or_section": current_section,
                "extraction_method": "DOCX extraction"
            })

        # Extract tables
        for table_number, table in enumerate(doc.tables, start=1):
            for row_number, row in enumerate(table.rows, start=1):
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )

                if row_text.strip():
                    results.append({
                        "text": row_text,
                        "source": path.name,
                        "page_or_section": (
                            f"Table {table_number}, Row {row_number}"
                        ),
                        "extraction_method": "DOCX table extraction"
                    })

    # Excel processing - all worksheets
    elif extension in [".xlsx", ".xlsm"]:
        workbook = load_workbook(path, data_only=True)

        for sheet in workbook.worksheets:
            headers = []

            for row_number, row in enumerate(
                sheet.iter_rows(values_only=True), start=1
            ):
                values = [
                    str(value) if value is not None else ""
                    for value in row
                ]

                if not any(value.strip() for value in values):
                    continue

                if row_number == 1:
                    headers = values
                    continue

                if headers:
                    text = " | ".join(
                        f"{headers[i]}: {values[i]}"
                        for i in range(min(len(headers), len(values)))
                        if values[i].strip()
                    )
                else:
                    text = " | ".join(values)

                if text.strip():
                    results.append({
                        "text": text,
                        "source": path.name,
                        "page_or_section": (
                            f"Sheet: {sheet.title}, Row: {row_number}"
                        ),
                        "extraction_method": "Excel extraction"
                    })

        workbook.close()

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    return results


if __name__ == "__main__":

    data_dir = Path(__file__).resolve().parent / "data"

    supported_files = [
        "company_policy.pdf",
        "it_security_policy.pdf",
        "employee_handbook.docx",
        "employee_data.xlsx"
    ]

    total_items = 0

    print("\nMULTI-FORMAT DOCUMENT LOADER TEST")
    print("=" * 55)

    for filename in supported_files:
        file_path = data_dir / filename

        if not file_path.exists():
            print(f"\nMISSING: {filename}")
            continue

        items = load_document(file_path)
        total_items += len(items)

        print(f"\nFile: {filename}")
        print(f"Extracted items: {len(items)}")

        for item in items[:3]:
            print(f"  Section: {item['page_or_section']}")
            print(f"  Method: {item['extraction_method']}")
            print(f"  Text: {item['text'][:100]}")

    print("\n" + "=" * 55)
    print(f"TOTAL EXTRACTED ITEMS: {total_items}")
    print("DOCUMENT LOADER TEST COMPLETED")
