"""HuggingFace Inference API service (free tier fallback)."""

import json
import logging
from typing import Optional, Dict, Any
import requests
from ..utils.config import config

logger = logging.getLogger(__name__)


class HuggingFaceService:
    """Service for HuggingFace Inference API (free tier: 1000 requests/month)."""

    def __init__(self):
        self.token = config.huggingface.token
        self.model = config.huggingface.model
        self.timeout = config.huggingface.timeout
        self.api_url = f"https://api-inference.huggingface.co/models/{self.model}"
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text using HuggingFace Inference API."""
        full_prompt = f"{system}\n\n{prompt}" if system else prompt

        payload = {
            "inputs": full_prompt,
            "parameters": {
                "max_new_tokens": max_tokens or 512,
                "temperature": temperature or 0.1,
                "return_full_text": False
            }
        }

        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "")
            return str(result)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                raise Exception("HuggingFace rate limit exceeded")
            raise Exception(f"HuggingFace error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"HuggingFace request failed: {e}")
            raise

    def extract_structured_data(self, prompt: str, data_type: str) -> str:
        """Extract structured data using HuggingFace."""
        system_prompt = f"You are a medical coding expert. Extract {data_type} from clinical text. Return JSON."
        
        full_prompt = f"""{prompt}

Return ONLY valid JSON array. No explanation."""

        try:
            response = self.generate(full_prompt, system_prompt, max_tokens=2048)
            return self._extract_json(response)
        except Exception as e:
            logger.error(f"HF extraction failed: {e}")
            return json.dumps([{"error": str(e)}])

    def lookup_medical_code(self, term: str, code_system: str, instruction: str) -> str:
        """Look up medical code using HuggingFace."""
        prompt = f"{instruction}: '{term}'. Return JSON with code, description, confidence_score."
        
        try:
            response = self.generate(prompt, max_tokens=512)
            return self._extract_json(response)
        except Exception as e:
            logger.error(f"HF code lookup failed: {e}")
            return json.dumps({"error": str(e)})

    def process_document(self, extracted_text: str) -> str:
        """Process document using HuggingFace."""
        prompt = f"""Extract medical information from this document.
Return JSON with: diagnoses, medications, procedures, raw_text.

Document: {extracted_text[:3000]}"""

        try:
            response = self.generate(
                prompt,
                system="You are a medical document processing assistant.",
                max_tokens=4096
            )
            return response
        except Exception as e:
            logger.error(f"HF document processing failed: {e}")
            return json.dumps({"error": str(e), "text": extracted_text})

    def _extract_json(self, response: str) -> str:
        """Extract JSON from response."""
        import re
        
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            return json_match.group(0)
        
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json_match.group(0)
        
        return response

    def health_check(self) -> Dict[str, Any]:
        """Check HuggingFace API health."""
        if not self.token:
            return {"status": "no_token", "message": "No HuggingFace token configured"}
        
        try:
            response = requests.get(
                "https://huggingface.co/api/whoami-v2",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                return {"status": "healthy", "authenticated": True}
        except Exception as e:
            return {"status": "error", "error": str(e)}
        
        return {"status": "unknown"}


huggingface_service = HuggingFaceService()