"""Document processor tool for extracting text from medical documents."""

import os
import json
from pypdf import PdfReader
from strands import tool
from ..services.llm_service import llm_service
from ..utils.config import config


@tool
def process_document(file_path: str) -> str:
    """
    Process a medical document (PDF or image) and extract its content.

    Args:
        file_path: Path to the document file (PDF or image)

    Returns:
        Extracted text content from the document
    """
    if not os.path.exists(file_path):
        return json.dumps({"error": f"File not found: {file_path}"})

    file_extension = os.path.splitext(file_path)[1].lower()

    if file_extension not in config.processing.supported_formats:
        return json.dumps({"error": f"Unsupported file format: {file_extension}"})

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > config.processing.max_file_size_mb:
        return json.dumps({"error": f"File too large: {file_size_mb:.1f}MB (max {config.processing.max_file_size_mb}MB)"})

    try:
        if file_extension == '.pdf':
            text = _process_pdf_traditional(file_path)
            if "error" in text.lower() or "image-based" in text.lower():
                return _use_ocr_fallback(file_path)
            return text
        else:
            return _use_ocr_fallback(file_path)

    except Exception as e:
        return json.dumps({"error": f"Error processing document: {str(e)}"})


def _process_pdf_traditional(file_path: str) -> str:
    """Extract text from a PDF file using PyPDF."""
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"

        if len(text.strip()) > 50:
            return text

        return json.dumps({"warning": "PDF appears to be image-based, trying OCR..."})

    except Exception as e:
        return json.dumps({"error": f"Error processing PDF: {str(e)}"})


def _use_ocr_fallback(file_path: str) -> str:
    """Use free OCR (Tesseract) for image-based documents."""
    try:
        import pytesseract
        from PIL import Image

        file_extension = os.path.splitext(file_path)[1].lower()

        # For PDFs, use pdf2image to convert pages to images first
        if file_extension == '.pdf':
            return _process_pdf_with_tesseract(file_path)

        # For images, use PIL directly
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image, config='--psm 6 --oem 3')

        if text.strip():
            return llm_service.process_document(text)

        return json.dumps({"error": "OCR produced no text"})

    except ImportError:
        return json.dumps({"error": "pytesseract not installed. Install: pip install pytesseract"})
    except Exception as e:
        return json.dumps({"error": f"OCR failed: {str(e)}"})


def _process_pdf_with_tesseract(file_path: str) -> str:
    """Extract text from PDF using Tesseract OCR via pdf2image."""
    try:
        from pdf2image import convert_from_path
        import pytesseract

        images = convert_from_path(file_path, dpi=300)
        if not images:
            return json.dumps({"error": "No pages found in PDF"})

        full_text = ""
        for page_num, image in enumerate(images, 1):
            page_text = pytesseract.image_to_string(image, config='--psm 6')
            full_text += f"[Page {page_num}]\n{page_text}\n\n"

        if len(full_text.strip()) > 50:
            return llm_service.process_document(full_text)

        return json.dumps({"error": "OCR produced no readable text"})

    except ImportError:
        return json.dumps({"error": "pdf2image not installed. Install: pip install pdf2image"})
    except Exception as e:
        return json.dumps({"error": f"PDF OCR failed: {str(e)}"})


def _use_llm_for_document(file_path: str) -> str:
    """Use LLM service for document processing."""
    try:
        return llm_service.process_document(file_path)
    except Exception as e:
        raise Exception(f"Error using LLM for document processing: {str(e)}")