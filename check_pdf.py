
import fitz
import os

pdf_path = "data/syllabus.pdf"

if os.path.exists(pdf_path):

    document = fitz.open(pdf_path)

    print("PDF opened successfully!")
    print("Total pages:", len(document))

    for page_number in range(min(3, len(document))):
        page = document[page_number]

        print(f"\n--- Page {page_number + 1} ---")
        print(page.get_text()[:500])

else:
    print("PDF not found!")
    print("Please check the data folder.")
