"""Ollama local LLM service for medical document processing."""

import json
import logging
from typing import Optional, Dict, Any, List
import requests
from ..utils.config import config

logger = logging.getLogger(__name__)


class OllamaService:
    """Service for interacting with local Ollama LLM."""

    def __init__(self):
        self.base_url = config.ollama.base_url
        self.model = config.ollama.model
        self.timeout = config.ollama.timeout
        self.temperature = config.ollama.temperature
        self.max_tokens = config.ollama.max_tokens

    def _make_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Make request to Ollama API."""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?")
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Ollama request timed out after {self.timeout}s")
        except requests.exceptions.HTTPError as e:
            raise Exception(f"Ollama HTTP error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text response from Ollama."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }

        if system:
            payload["system"] = system

        result = self._make_request(payload)
        return result.get("response", "")

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Chat with Ollama using message history."""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            return result.get("message", {}).get("content", "")
        except Exception as e:
            logger.error(f"Ollama chat error: {e}")
            raise

    def extract_structured_data(self, prompt: str, data_type: str) -> str:
        """Extract structured medical data from clinical text."""
        system_prompt = self._get_system_prompt_for_type(data_type)
        
        full_prompt = prompt + "\n\nOutput ONLY valid JSON array. No markdown, no explanation."

        try:
            response = self.generate(
                prompt=full_prompt,
                system=system_prompt,
                max_tokens=2048
            )
            return self._extract_json(response)
        except Exception as e:
            logger.error(f"Structured data extraction failed: {e}")
            return json.dumps([{"error": str(e)}])

    def lookup_medical_code(self, term: str, code_system: str, instruction: str) -> str:
        """Look up medical code using Ollama."""
        prompt = f"""{instruction}: "{term}"

Return ONLY valid JSON with this format:
{{"code": "...", "description": "...", "confidence_score": "..."}}"""

        try:
            response = self.generate(
                prompt=prompt,
                system="You are a medical coding expert. Return accurate medical codes.",
                max_tokens=512
            )
            return self._extract_json(response)
        except Exception as e:
            logger.error(f"Medical code lookup failed: {e}")
            return json.dumps({"error": str(e)})

    def process_document(self, extracted_text: str) -> str:
        """Process document text to extract medical information."""
        prompt = f"""Extract all medical information from this document.
Include: diagnoses, medications, treatments, procedures, patient info if present.

Return as structured JSON with keys: diagnoses, medications, procedures, raw_text

Document:
{extracted_text[:5000]}"""

        try:
            response = self.generate(
                prompt=prompt,
                system="You are a medical document processing assistant. Extract structured medical data.",
                max_tokens=4096
            )
            return response
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return json.dumps({"error": str(e), "text": extracted_text})

    def _get_system_prompt_for_type(self, data_type: str) -> str:
        """Get system prompt for specific data type."""
        prompts = {
            "diagnoses": """You are a medical coding expert specializing in ICD-10 codes.
Extract diagnoses from clinical text and provide accurate ICD-10 codes.
Always include confidence scores. Be precise and evidence-based.""",
            "medications": """You are a medical coding expert specializing in RxNorm codes.
Extract medications from clinical text and provide accurate RxNorm codes.
Include dosage and frequency when available. Always include confidence scores.""",
            "procedures": """You are a medical coding expert specializing in SNOMED CT codes.
Extract procedures and treatments from clinical text and provide accurate SNOMED CT codes.
Always include confidence scores.""",
            "treatments": """You are a medical coding expert specializing in SNOMED CT codes.
Extract treatments and procedures from clinical text and provide accurate SNOMED CT codes.
Always include confidence scores."""
        }
        return prompts.get(data_type, "You are a medical coding expert.")

    def _extract_json(self, response: str) -> str:
        """Extract JSON from model response."""
        import re
        
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            return json_match.group(0)
        
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json_match.group(0)
        
        return response

    def health_check(self) -> Dict[str, Any]:
        """Check if Ollama is available and healthy."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "") for m in models]
                return {
                    "status": "healthy",
                    "connected": True,
                    "available_models": model_names,
                    "current_model": self.model
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": str(e)
            }


ollama_service = OllamaService()