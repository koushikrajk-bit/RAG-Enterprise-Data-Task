
from pathlib import Path
from collections import Counter
import re
import time

import pymupdf
from pdf2image import convert_from_path
import pytesseract

# Configure Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

PDF_PATH = DATA_DIR / "scanned_sample.pdf"

POPPLER_PATH = (
    r"C:\Users\Admin\Downloads\poppler-26.09.0\Library\bin"
)

OUTPUT_DIR.mkdir(exist_ok=True)

# Reference text used to estimate OCR accuracy
ORIGINAL_TEXT = """SCANNED DOCUMENT - EMPLOYEE HANDBOOK

Company Name: ABC Technologies

1. Working Hours
Employees should work from 9:00 AM to 6:00 PM, Monday to Friday.

2. Leave Policy
Employees receive 18 days of paid leave every year.

3. Security Policy
Employees must protect company information and never share passwords.

4. Support
For technical assistance, contact the IT support team.
"""


# --------------------------------------------------
# NORMAL TEXT EXTRACTION + OCR FALLBACK
# --------------------------------------------------

def extract_text(pdf_path):

    document = pymupdf.open(pdf_path)
    results = []

    for page_number, page in enumerate(document, start=1):

        start_time = time.time()

        normal_text = page.get_text("text")

        if len(normal_text.strip()) < 20:

            print(f"Page {page_number}: Using OCR...")

            images = convert_from_path(
                pdf_path,
                dpi=300,
                first_page=page_number,
                last_page=page_number,
                poppler_path=POPPLER_PATH
            )

            extracted_text = pytesseract.image_to_string(
                images[0],
                lang="eng"
            )

            method = "OCR"

        else:

            extracted_text = normal_text
            method = "Normal PDF Extraction"

        elapsed_time = time.time() - start_time

        results.append({
            "page": page_number,
            "text": extracted_text,
            "method": method,
            "time_seconds": round(elapsed_time, 3)
        })

        print(
            f"Page {page_number}: {method} "
            f"| Time: {elapsed_time:.3f} seconds"
        )

    document.close()

    return results


# --------------------------------------------------
# OCR ACCURACY ESTIMATION
# --------------------------------------------------

def calculate_accuracy(reference, extracted):

    def clean_words(text):
        return re.findall(r"\b\w+\b", text.lower())

    reference_words = clean_words(reference)
    extracted_words = clean_words(extracted)

    reference_counts = Counter(reference_words)
    extracted_counts = Counter(extracted_words)

    matched_words = sum(
        (reference_counts & extracted_counts).values()
    )

    if not reference_words:
        return 0.0

    accuracy = matched_words / len(reference_words) * 100

    return round(accuracy, 2)


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    if not PDF_PATH.exists():
        print("Scanned PDF not found:", PDF_PATH)
        return

    print("=" * 55)
    print("TASK 2 - SCANNED PDF OCR")
    print("=" * 55)

    results = extract_text(PDF_PATH)

    all_text = ""

    for result in results:

        all_text += (
            f"\n--- PAGE {result['page']} ---\n"
            + result["text"]
        )

    # Save OCR output
    output_file = OUTPUT_DIR / "ocr_output.txt"
    output_file.write_text(all_text, encoding="utf-8")

    # Compare OCR with original reference text
    accuracy = calculate_accuracy(
        ORIGINAL_TEXT,
        results[0]["text"]
    )

    # Comparison report
    report = f"""
OCR COMPARISON REPORT
=====================

Reference text word count:
{len(re.findall(r'\\b\\w+\\b', ORIGINAL_TEXT))}

OCR accuracy estimate:
{accuracy}%

OCR method:
{results[0]['method']}

OCR processing time:
{results[0]['time_seconds']} seconds

OCR FAILURE REASONS AND IMPROVEMENTS
====================================

1. Low image resolution:
   Improvement: Scan at 300 DPI or higher.

2. Skewed or rotated pages:
   Improvement: Straighten and correct page orientation
   before OCR.

3. Poor image quality or incorrect language:
   Improvement: Improve contrast, remove noise, and
   install the correct Tesseract language pack.
"""

    report_file = OUTPUT_DIR / "comparison_report.txt"
    report_file.write_text(report, encoding="utf-8")

    print("\nOCR EXTRACTED TEXT")
    print("-" * 55)
    print(results[0]["text"])

    print("\nOCR ACCURACY ESTIMATE:", accuracy, "%")

    print("\nOCR FAILURE REASONS")
    print("1. Low image resolution")
    print("2. Skewed or rotated pages")
    print("3. Poor image quality or incorrect language")

    print("\nOUTPUT FILES CREATED:")
    print(output_file)
    print(report_file)

    print("\nTASK 2 OCR COMPLETED")


if __name__ == "__main__":
    main()
