"""Unified LLM service supporting multiple providers."""

import logging
from typing import Optional, Dict, Any, List
from .ollama_service import OllamaService, ollama_service

logger = logging.getLogger(__name__)


class LLMService:
    """Unified LLM service with provider fallback chain."""

    def __init__(self):
        self.provider = None
        self._initialize_provider()

    def _initialize_provider(self):
        from ..utils.config import config
        
        provider = config.llm_provider.lower()
        
        if provider == "ollama":
            self.provider = ollama_service
            logger.info("Using Ollama as primary LLM provider")
        elif provider == "huggingface":
            from .huggingface_service import huggingface_service
            self.provider = huggingface_service
            logger.info("Using HuggingFace as primary LLM provider")
        elif provider == "bedrock" and config.aws.enabled:
            from .bedrock_service import bedrock_service
            self.provider = bedrock_service
            logger.info("Using AWS Bedrock as LLM provider")
        else:
            logger.warning(f"Provider '{provider}' not available, falling back to Ollama")
            self.provider = ollama_service

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text using the configured provider."""
        try:
            return self.provider.generate(prompt, system, temperature, max_tokens)
        except Exception as e:
            logger.error(f"Primary provider failed: {e}, trying fallback")
            return self._fallback_generate(prompt, system, temperature, max_tokens)

    def _fallback_generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Try fallback providers if primary fails."""
        from .huggingface_service import huggingface_service
        from ..utils.config import config

        # Try HuggingFace first (only if token is configured)
        if config.huggingface.token:
            try:
                return huggingface_service.generate(prompt, system, temperature, max_tokens)
            except Exception as e:
                logger.error(f"HuggingFace fallback failed: {e}")
        else:
            logger.debug("HuggingFace fallback skipped (no token configured)")

        # Try Bedrock if enabled
        if config.aws.enabled:
            try:
                from .bedrock_service import bedrock_service
                return bedrock_service.generate(prompt, system, temperature, max_tokens)
            except Exception as e:
                logger.error(f"Bedrock fallback also failed: {e}")

        return "Error: No LLM providers available. Please check Ollama installation or AWS credentials."

    def extract_structured_data(self, prompt: str, data_type: str) -> str:
        """Extract structured medical data."""
        try:
            return self.provider.extract_structured_data(prompt, data_type)
        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            return '[{"error": "Extraction failed"}]'

    def lookup_medical_code(self, term: str, code_system: str, instruction: str) -> str:
        """Look up medical code."""
        try:
            return self.provider.lookup_medical_code(term, code_system, instruction)
        except Exception as e:
            logger.error(f"Code lookup failed: {e}")
            return '{"error": "Lookup failed"}'

    def process_document(self, extracted_text: str) -> str:
        """Process document text."""
        try:
            return self.provider.process_document(extracted_text)
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return '{"error": "Processing failed"}'

    def health_check(self) -> Dict[str, Any]:
        """Check health of all providers."""
        from ..utils.config import config
        
        results = {
            "configured_provider": config.llm_provider,
            "providers": {}
        }
        
        try:
            results["providers"]["ollama"] = ollama_service.health_check()
        except Exception as e:
            results["providers"]["ollama"] = {"status": "error", "error": str(e)}
        
        try:
            from .huggingface_service import huggingface_service
            results["providers"]["huggingface"] = huggingface_service.health_check()
        except Exception as e:
            results["providers"]["huggingface"] = {"status": "error", "error": str(e)}
        
        if config.aws.enabled:
            try:
                from .bedrock_service import bedrock_service
                results["providers"]["bedrock"] = bedrock_service.health_check()
            except Exception as e:
                results["providers"]["bedrock"] = {"status": "error", "error": str(e)}
        
        return results


llm_service = LLMService()