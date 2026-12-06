import os
import re
import io

import pymupdf
import pytesseract
from PIL import Image
from docx import Document


# Windows location of the Tesseract application.
# Remove this line if tesseract.exe is already available on PATH.
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def ocr_pdf_page(page, dpi=300):
    """
    Convert one PDF page into an image and extract text using OCR.
    """

    zoom = dpi / 72
    matrix = pymupdf.Matrix(zoom, zoom)

    pixmap = page.get_pixmap(
        matrix=matrix,
        alpha=False
    )

    image_bytes = pixmap.tobytes("png")
    image = Image.open(io.BytesIO(image_bytes))

    return pytesseract.image_to_string(
        image,
        lang="eng",
        config="--psm 6"
    )


def extract_pdf_text(file_path):
    """
    Extract selectable text from a PDF.

    OCR is used only for pages that do not contain enough selectable text.
    """

    extracted_pages = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            normal_text = page.get_text("text").strip()

            # A page with at least 20 characters probably contains
            # selectable text and does not need OCR.
            if len(normal_text) >= 20:
                extracted_pages.append(normal_text)
                continue

            print(f"Page {page_number}: running OCR...")

            ocr_text = ocr_pdf_page(page).strip()
            extracted_pages.append(ocr_text)

    text = "\n".join(extracted_pages).strip()

    if not text:
        raise ValueError(
            "No text could be extracted from the PDF, even with OCR."
        )

    return text


def extract_docx_text(file_path):
    """
    Extract text from DOCX paragraphs and tables.
    """

    document = Document(file_path)
    extracted_parts = []

    # Ordinary paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            extracted_parts.append(paragraph.text.strip())

    # Text inside tables
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                cell_text = cell.text.strip()

                if cell_text:
                    extracted_parts.append(cell_text)

    text = "\n".join(extracted_parts).strip()

    if not text:
        raise ValueError("No text was found in the DOCX file.")

    return text


def extract_text(file_path):
    """
    Extract text from a PDF or DOCX resume.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Resume file was not found: {file_path}"
        )

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    if extension == ".docx":
        return extract_docx_text(file_path)

    raise ValueError(
        "Unsupported file type. Only PDF and DOCX files are supported."
    )


def clean_text(text):
    """
    Normalise whitespace while preserving useful line breaks.
    """

    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)

    return text.strip()