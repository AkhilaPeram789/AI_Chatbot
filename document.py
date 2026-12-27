
import pymupdf
import os

def extract_pdf(pdf_path):

    if not os.path.exists(pdf_path):
        print("PDF file not found!")
        return []

    document = pymupdf.open(pdf_path)

    pages = []

    for page_number, page in enumerate(document):

        text = page.get_text()

        if text.strip():
            pages.append({
                "page": page_number + 1,
                "text": text
            })

    document.close()

    return pages


if __name__ == "__main__":

    pdf_path = "data/syllabus.pdf"

    pages = extract_pdf(pdf_path)

    print("PDF extraction completed!")
    print("Total pages extracted:", len(pages))

    if pages:
        print("\nFirst page preview:")
        print(pages[0]["text"][:1000])
