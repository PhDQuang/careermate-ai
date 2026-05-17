import fitz  # PyMuPDF
from typing import BinaryIO


def extract_text_from_pdf(uploaded_file: BinaryIO) -> str:
    """
    Extract plain text from an uploaded PDF file.

    Args:
        uploaded_file: File-like object from Streamlit file_uploader.

    Returns:
        Extracted text as a string.
    """
    try:
        pdf_bytes = uploaded_file.read()

        if not pdf_bytes:
            return ""

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")

        text_pages = []

        for page_index, page in enumerate(doc):
            page_text = page.get_text("text")
            if page_text:
                text_pages.append(f"\n--- Page {page_index + 1} ---\n{page_text}")

        doc.close()

        full_text = "\n".join(text_pages).strip()
        return full_text

    except Exception as e:
        raise RuntimeError(f"Failed to extract text from PDF: {e}")