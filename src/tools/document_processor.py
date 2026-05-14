"""Document processor tool for extracting text from medical documents."""

import os
import json
from pypdf import PdfReader
from strands import tool
from ..services.bedrock_service import bedrock_service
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
            try:
                return _use_bedrock_for_document(file_path)
            except Exception as e:
                print(f"Bedrock processing failed, falling back to PDF extraction: {str(e)}")
                return _process_pdf_traditional(file_path)
        else:
            return _use_bedrock_for_document(file_path)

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

        return json.dumps({"error": "PDF appears to be image-based and requires Bedrock for processing"})

    except Exception as e:
        return json.dumps({"error": f"Error processing PDF: {str(e)}"})


def _use_bedrock_for_document(file_path: str) -> str:
    """Use Amazon Bedrock for document processing."""
    try:
        return bedrock_service.process_document(file_path)
    except Exception as e:
        raise Exception(f"Error using Bedrock for document processing: {str(e)}")