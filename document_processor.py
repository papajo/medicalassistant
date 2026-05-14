#!/usr/bin/env python3

import os
import json
import subprocess
from pathlib import Path

# import boto3  # AWS Bedrock - COMMENTED OUT (use free alternatives instead)
import base64

from pypdf import PdfReader
from PIL import Image
import pytesseract
from pdf2image import convert_from_path

from strands import tool

# Configuration for LLM provider
LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'ollama')  # 'ollama', 'huggingface', 'bedrock'
OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'qwen2.5-coder:7b')


@tool
def process_document(file_path: str) -> str:
    """
    Process a medical document (PDF or image) and extract its content.

    Uses Tesseract OCR (free, open source) as primary method.
    Falls back to PyPDF for text-based PDFs.

    Args:
        file_path: Path to the document file (PDF or image)

    Returns:
        Extracted text content from the document
    """
    if not os.path.exists(file_path):
        return json.dumps({"error": f"File not found: {file_path}"})

    file_extension = os.path.splitext(file_path)[1].lower()

    try:
        if file_extension == '.pdf':
            # For PDFs: try text extraction first, then OCR for scanned/image PDFs
            return _process_pdf_with_ocr(file_path)

        # Process image files with Tesseract OCR
        elif file_extension in ['.jpg', '.jpeg', '.png', '.tiff', '.bmp']:
            return _process_image_with_tesseract(file_path)

        else:
            return json.dumps({"error": f"Unsupported file format: {file_extension}"})

    except Exception as e:
        return json.dumps({"error": f"Error processing document: {str(e)}"})


def _process_pdf_with_ocr(file_path: str) -> str:
    """Process PDF - try text extraction first, then OCR if needed."""
    # First try: extract text directly (works for text-based PDFs)
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        # If we got meaningful text, return it
        if len(text.strip()) > 100:
            return text

        # If minimal text, PDF is likely scanned - use OCR
        print("PDF appears to be scanned, using OCR...")
    except Exception as e:
        print(f"PDF text extraction failed: {e}")

    # Second try: use OCR via pdf2image + Tesseract
    return _process_pdf_with_tesseract(file_path)


def _process_pdf_with_tesseract(file_path: str) -> str:
    """Extract text from PDF using Tesseract OCR via pdf2image."""
    try:
        # Convert PDF pages to images
        images = convert_from_path(file_path, dpi=300)

        if not images:
            return json.dumps({"error": "No pages found in PDF"})

        full_text = ""
        for page_num, image in enumerate(images, 1):
            # Extract text using Tesseract
            page_text = pytesseract.image_to_string(image, config='--psm 6')
            full_text += f"[Page {page_num}]\n{page_text}\n\n"

        if len(full_text.strip()) > 50:
            return full_text
        else:
            return json.dumps({"error": "OCR produced no readable text"})

    except Exception as e:
        return json.dumps({"error": f"PDF OCR failed: {str(e)}"})


def _process_image_with_tesseract(file_path: str) -> str:
    """Extract text from an image using Tesseract OCR."""
    try:
        image = Image.open(file_path)

        # Perform OCR with config for better medical text accuracy
        config = '--psm 6 --oem 3'  # PSM 6 = Assume a single uniform block of text
        text = pytesseract.image_to_string(image, config=config)

        if len(text.strip()) > 50:
            return text
        else:
            return json.dumps({"error": "OCR produced no readable text"})

    except Exception as e:
        return json.dumps({"error": f"Image OCR failed: {str(e)}"})


# =============================================================================
# AWS Bedrock - COMMENTED OUT (Free alternatives implemented above)
# To re-enable: uncomment and ensure AWS credentials are configured
# =============================================================================
"""
def _use_bedrock_for_document(file_path: str) -> str:
    # Use Amazon Bedrock for document processing.
    try:
        bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=os.environ.get('AWS_REGION', 'us-east-1')
        )

        with open(file_path, 'rb') as file:
            file_bytes = file.read()
            base64_data = base64.b64encode(file_bytes).decode('utf-8')

        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension == '.pdf':
            media_type = 'application/pdf'
        elif file_extension == '.png':
            media_type = 'image/png'
        elif file_extension in ['.jpg', '.jpeg']:
            media_type = 'image/jpeg'
        elif file_extension == '.tiff':
            media_type = 'image/tiff'
        elif file_extension == '.bmp':
            media_type = 'image/bmp'
        else:
            media_type = 'application/octet-stream'

        model_id = os.environ.get('BEDROCK_MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0')

        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": base64_data
                            }
                        },
                        {
                            "type": "text",
                            "text": "Extract all text content from this medical document."
                        }
                    ]
                }
            ]
        }

        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(request_body)
        )

        response_body = json.loads(response['body'].read().decode('utf-8'))
        return response_body['content'][0]['text']

    except Exception as e:
        raise Exception(f"Error using Bedrock for document processing: {str(e)}")
"""


# =============================================================================
# LLM Provider Functions - For entity extraction
# =============================================================================

def call_llm(prompt: str, system_prompt: str = None) -> str:
    """
    Call LLM using configured provider (ollama, huggingface, or bedrock).

    Args:
        prompt: User prompt
        system_prompt: Optional system prompt

    Returns:
        LLM response text
    """
    if LLM_PROVIDER == 'ollama':
        return _call_ollama(prompt, system_prompt)
    elif LLM_PROVIDER == 'huggingface':
        return _call_huggingface(prompt, system_prompt)
    elif LLM_PROVIDER == 'bedrock':
        return _call_bedrock(prompt, system_prompt)
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER}")


def _call_ollama(prompt: str, system_prompt: str = None) -> str:
    """Call Ollama local LLM."""
    import requests

    url = f"{OLLAMA_BASE_URL}/api/chat"

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    response = requests.post(url, json={
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False
    })

    if response.status_code != 200:
        raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

    result = response.json()
    return result.get("message", {}).get("content", "")


def _call_huggingface(prompt: str, system_prompt: str = None) -> str:
    """Call Hugging Face Inference API."""
    import requests

    hf_token = os.environ.get('HUGGINGFACE_TOKEN')
    if not hf_token:
        raise ValueError("HUGGINGFACE_TOKEN not set")

    full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

    response = requests.post(
        "https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-1B-Instruct",
        headers={"Authorization": f"Bearer {hf_token}"},
        json={"inputs": full_prompt}
    )

    if response.status_code != 200:
        raise Exception(f"HuggingFace API error: {response.status_code}")

    result = response.json()
    if isinstance(result, list) and len(result) > 0:
        return result[0].get("generated_text", "")
    return str(result)


def _call_bedrock(prompt: str, system_prompt: str = None) -> str:
    """Call AWS Bedrock (commented out - kept for reference)."""
    # import boto3
    # import json

    # bedrock_runtime = boto3.client(
    #     service_name='bedrock-runtime',
    #     region_name=os.environ.get('AWS_REGION', 'us-east-1')
    # )

    # model_id = os.environ.get('BEDROCK_MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0')

    # if system_prompt:
    #     full_prompt = f"{system_prompt}\n\n{prompt}"
    # else:
    #     full_prompt = prompt

    # request_body = {
    #     "anthropic_version": "bedrock-2023-05-31",
    #     "max_tokens": 2048,
    #     "messages": [
    #         {
    #             "role": "user",
    #             "content": full_prompt
    #         }
    #     ]
    # }

    # response = bedrock_runtime.invoke_model(
    #     modelId=model_id,
    #     body=json.dumps(request_body)
    # )

    # response_body = json.loads(response['body'].read().decode('utf-8'))
    # return response_body['content'][0]['text']

    raise NotImplementedError("Bedrock is commented out. Use 'ollama' or 'huggingface' provider.")