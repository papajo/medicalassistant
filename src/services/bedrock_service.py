"""Amazon Bedrock service for document processing and code lookup."""

import json
import base64
import os
import boto3
from typing import Optional, Dict, Any
from ..utils.config import config


class BedrockService:
    """Service for interacting with Amazon Bedrock."""

    def __init__(self):
        """Initialize Bedrock client."""
        self._client = None
        self._model_id = config.aws.bedrock_model_id

    @property
    def client(self) -> boto3.client:
        """Lazy initialization of Bedrock client."""
        if self._client is None:
            self._client = boto3.client(
                service_name='bedrock-runtime',
                region_name=config.aws.region
            )
        return self._client

    def process_document(self, file_path: str, extracted_text: str = "") -> str:
        """
        Use Bedrock to extract text from document image/PDF.

        Args:
            file_path: Path to the document
            extracted_text: Existing extracted text (if any)

        Returns:
            Extracted text content
        """
        if not extracted_text:
            # Use Bedrock for image/PDF processing
            with open(file_path, 'rb') as f:
                file_bytes = f.read()
                base64_data = base64.b64encode(file_bytes).decode('utf-8')

            media_type = self._get_media_type(file_path)

            prompt = "Extract all text content from this medical document. Preserve the formatting as much as possible. Include all medical terms, diagnoses, medications, and treatments. Be thorough and capture all details from the document."

            response = self._invoke_model(
                prompt=prompt,
                media_type=media_type,
                base64_data=base64_data,
                max_tokens=config.processing.bedrock_max_tokens_doc
            )

            return response
        return extracted_text

    def extract_structured_data(self, prompt: str, data_type: str) -> str:
        """
        Extract structured medical data from clinical text.

        Args:
            prompt: Prompt for extraction
            data_type: Type of data (diagnoses, medications, procedures)

        Returns:
            JSON string with extracted data
        """
        enhanced_prompt = self._enhance_prompt_for_data_type(prompt, data_type)

        response = self._invoke_model(
            prompt=enhanced_prompt,
            max_tokens=config.processing.bedrock_max_tokens_structured
        )

        return self._extract_json_from_response(response)

    def lookup_medical_code(
        self,
        term: str,
        code_system: str,
        instruction: str
    ) -> str:
        """
        Look up medical code using Bedrock.

        Args:
            term: Medical term to look up
            code_system: ICD-10, RxNorm, or SNOMED CT
            instruction: Specific instruction for the lookup

        Returns:
            JSON string with code information
        """
        prompt = f"{instruction}: \"{term}\"\n\nReturn the result in this exact JSON format with confidence scores."

        response = self._invoke_model(
            prompt=prompt,
            max_tokens=1024
        )

        return self._extract_json_from_response(response)

    def _invoke_model(
        self,
        prompt: str,
        media_type: Optional[str] = None,
        base64_data: Optional[str] = None,
        max_tokens: int = 4096
    ) -> str:
        """Invoke Bedrock model with request."""
        content = []

        if base64_data and media_type:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": base64_data
                }
            })

        content.append({
            "type": "text",
            "text": prompt
        })

        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "temperature": config.processing.bedrock_temperature,
            "messages": [
                {
                    "role": "user",
                    "content": content
                }
            ]
        }

        try:
            response = self.client.invoke_model(
                modelId=self._model_id,
                body=json.dumps(request_body)
            )

            response_body = json.loads(response['body'].read().decode('utf-8'))
            return response_body['content'][0]['text']

        except Exception as e:
            raise Exception(f"Error invoking Bedrock: {str(e)}")

    def _enhance_prompt_for_data_type(self, prompt: str, data_type: str) -> str:
        """Add data-type-specific instructions to prompt."""
        if data_type == "diagnoses":
            prompt += """
Each diagnosis object should have this exact format:
{
    "diagnosis": "The diagnosis as mentioned in the text",
    "ICD10_code": "The ICD-10 code",
    "description": "The official ICD-10 description",
    "confidence_score": "95%"
}
"""
        elif data_type == "medications":
            prompt += """
Each medication object should have this exact format:
{
    "medication": "The medication name as mentioned in the text",
    "RxNorm_code": "The RxNorm code",
    "description": "The standard RxNorm name",
    "dosage": "The dosage if specified (or null)",
    "frequency": "The frequency if specified (or null)",
    "confidence_score": "95%"
}
"""
        elif data_type in ["treatments", "procedures"]:
            prompt += """
Each treatment/procedure object should have this exact format:
{
    "procedure": "The treatment/procedure as mentioned in the text",
    "SNOMED_code": "The SNOMED CT code",
    "description": "The official SNOMED CT description",
    "confidence_score": "95%"
}
"""
        return prompt

    def _extract_json_from_response(self, response: str) -> str:
        """Extract JSON from model response."""
        import re

        json_match = re.search(r'```json\n(.*?)\n```', response, re.DOTALL)
        if json_match:
            return json_match.group(1)

        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json_match.group(0)

        return response

    def _get_media_type(self, file_path: str) -> str:
        """Get media type based on file extension."""
        ext = os.path.splitext(file_path)[1].lower()
        media_types = {
            '.pdf': 'application/pdf',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.tiff': 'image/tiff',
            '.bmp': 'image/bmp'
        }
        return media_types.get(ext, 'application/octet-stream')


bedrock_service = BedrockService()