#!/usr/bin/env python3
"""
Custom Ollama Model for Strands Agent.

This allows using Ollama (local LLM) instead of AWS Bedrock with the Strands framework.
"""

import json
import os
from typing import Any, Optional

import requests
from strands.models import Model, BaseModelConfig


class OllamaModel(Model):
    """
    A Model implementation that uses Ollama instead of AWS Bedrock.

    Usage:
        from ollama_model import OllamaModel
        agent = Agent(model=OllamaModel())

    Environment variables:
        OLLAMA_BASE_URL: Ollama server URL (default: http://localhost:11434)
        OLLAMA_MODEL: Model name (default: qwen2.5-coder:7b)
    """

    def __init__(
        self,
        model_id: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: int = 300,
    ):
        self.base_url = base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model_id or os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:7b")
        self.timeout = timeout
        self._config = BaseModelConfig()

    def get_config(self) -> BaseModelConfig:
        """Return the model configuration."""
        return self._config

    def _invoke(self, messages: list[dict], **kwargs) -> dict:
        """Internal method for Strands framework compatibility."""
        system_prompt = None
        user_prompt = ""

        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")

            if role == "system":
                system_prompt = content
            elif role == "user":
                user_prompt = content

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        response = requests.post(url, json=payload, timeout=self.timeout)

        if response.status_code != 200:
            raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

        result = response.json()
        response_content = result.get("message", {}).get("content", "")

        # Return in Strands format
        return {
            "content": [
                {"text": response_content}
            ]
        }

    def __call__(
        self,
        prompt: str,
        *,
        system_prompt: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        **kwargs,
    ) -> str:
        """Call the Ollama API and return the response."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        response = requests.post(url, json=payload, timeout=self.timeout)

        if response.status_code != 200:
            raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

        result = response.json()
        return result.get("message", {}).get("content", "")

    def stream(self, *args, **kwargs):
        """Streaming - yield chunks as they come."""
        messages = args[0] if args else kwargs.get('messages', [])
        result = self._invoke(messages, **kwargs)
        yield result["content"][0]["text"]

    def structured_output(self, prompt: str, **kwargs):
        """Structured output - delegate to regular call for now."""
        return self(prompt, **kwargs)

    def update_config(self, **kwargs):
        """Update model configuration."""
        pass

    def batch(self, prompts: list[str], **kwargs) -> list[str]:
        """Batch inference - not optimized for Ollama but implemented for compatibility."""
        return [self(p, **kwargs) for p in prompts]