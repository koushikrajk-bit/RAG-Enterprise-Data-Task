
import fitz
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

PDF_PATH = DATA_DIR / "company_policy.pdf"


# ------------------------------------------------
# STEP 1: CREATE SAMPLE PDF IF IT DOES NOT EXIST
# ------------------------------------------------

def create_sample_pdf():

    if PDF_PATH.exists():
        return

    doc = fitz.open()

    policy_pages = [
        ("Company Policy Manual", "This document describes company policies and employee guidelines."),
        ("Introduction", "Our organization follows professional standards and employee-friendly practices."),
        ("Leave Policy", "Employees are entitled to 20 days of paid leave annually."),
        ("Attendance", "Employees must report to work on time. Attendance is recorded daily."),
        ("Working Hours", "The standard working schedule is 9 AM to 6 PM, Monday through Friday."),
        ("Code of Conduct", "Employees must maintain professional behavior and respect colleagues."),
        ("Information Security", "Company data must be protected. Confidential information must not be shared."),
        ("Work From Home", "Employees may request remote work with manager approval."),
        ("Performance Review", "Employee performance is reviewed every six months."),
        ("Salary and Benefits", "Employees receive monthly salaries and applicable benefits."),
        ("Employee Responsibilities", "Employees must complete assigned work and maintain quality."),
        ("Conclusion", "All employees must understand and follow company policies.")
    ]

    for heading, content in policy_pages:

        page = doc.new_page()

        page.insert_text(
            (72, 90),
            heading,
            fontsize=22,
            fontname="helv"
        )

        page.insert_textbox(
            fitz.Rect(72, 130, 520, 400),
            content,
            fontsize=12,
            fontname="helv"
        )

    doc.save(PDF_PATH)
    doc.close()


# ------------------------------------------------
# STEP 2: EXTRACT DIGITAL PDF
# ------------------------------------------------

def extract_pdf():

    doc = fitz.open(PDF_PATH)

    page_results = []
    all_headings = []
    total_time = 0

    print("\n========== DIGITAL PDF EXTRACTION ==========")

    print(f"Source: {PDF_PATH.name}")
    print(f"Total Pages: {len(doc)}")

    for page_number, page in enumerate(doc, start=1):

        start_time = time.perf_counter()

        # Extract complete page text
        text = page.get_text("text")

        # Extract layout blocks
        blocks = page.get_text("blocks")

        # Extract font information
        page_dict = page.get_text("dict")

        headings = []

        # Detect headings using font size
        for block in page_dict["blocks"]:

            if "lines" not in block:
                continue

            for line in block["lines"]:

                for span in line["spans"]:

                    font_size = span["size"]
                    heading_text = span["text"].strip()

                    if font_size >= 18 and heading_text:
                        headings.append(heading_text)

                        all_headings.append(
                            (heading_text, page_number)
                        )

        extraction_time = time.perf_counter() - start_time
        total_time += extraction_time

        # Save page information
        page_data = {
            "source": PDF_PATH.name,
            "page": page_number,
            "text": text,
            "headings": headings
        }

        page_results.append(page_data)

        print(
            f"Page {page_number}: "
            f"{len(text)} characters | "
            f"Time: {extraction_time:.4f} seconds"
        )

        # Print first 3 layout blocks of page 1
        if page_number == 1:

            print("\nFirst 3 layout blocks of Page 1:")

            for block in blocks[:3]:
                print(block)

    doc.close()

    # Save JSON output
    output_file = OUTPUT_DIR / "extracted_pages.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            page_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== EXTRACTION SUMMARY ==========")

    print(f"Pages: {len(page_results)}")
    print(f"Total Extraction Time: {total_time:.4f} seconds")
    print(f"Headings: {all_headings}")

    print(f"\nJSON saved to: {output_file}")


# ------------------------------------------------
# MAIN PROGRAM
# ------------------------------------------------

if __name__ == "__main__":

    create_sample_pdf()

    extract_pdf()
