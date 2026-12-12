
from src.document_processor import process_pdf

PDF_PATH = r"C:\Users\Dhruv gheewala\Downloads\Project_Report.pdf"

try:
    with open(PDF_PATH, "rb") as pdf:
        chunks = process_pdf(
            pdf,
            document_id="processor_test",
        )

    print(f"Total chunks: {len(chunks)}")

    if chunks:
        print("\nFirst chunk:")
        print(chunks[0])

        required_keys = {"text", "page", "document_id", "source"}

        assert required_keys.issubset(chunks[0].keys())
        assert all(chunk["text"].strip() for chunk in chunks)

        print("\nPDF processing test PASSED!")

    else:
        print("No text extracted. Check whether the PDF is scanned.")

except FileNotFoundError:
    print(f"PDF not found: {PDF_PATH}")
