from pypdf import PdfReader


def process_pdf(pdf_file, document_id, chunk_size=500, overlap=50):
    """Extract text page by page and return chunks with source metadata.

    Each chunk keeps its original PDF page number so answers can cite sources.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    # Streamlit UploadedFile objects are file-like; reset before reading.
    if hasattr(pdf_file, "seek"):
        pdf_file.seek(0)

    reader = PdfReader(pdf_file)
    source_name = getattr(pdf_file, "name", "uploaded.pdf")
    chunks = []
    step = chunk_size - overlap

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        words = page_text.split()

        if not words:
            continue

        for start in range(0, len(words), step):
            chunk_text = " ".join(words[start:start + chunk_size]).strip()
            if not chunk_text:
                continue

            chunks.append({
                "text": chunk_text,
                "page": page_number,
                "document_id": document_id,
                "source": source_name,
            })

            if start + chunk_size >= len(words):
                break

    return chunks
