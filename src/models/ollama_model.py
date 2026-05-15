"""Custom Ollama Model for Strands Agent.

This allows using Ollama (local LLM) instead of AWS Bedrock with the Strands framework.
Falls back to raw requests if the `ollama` package is not installed.
"""

import json
import os
import logging
from typing import Any, Optional

from strands.models import Model, BaseModelConfig

logger = logging.getLogger(__name__)


class OllamaModel(Model):
    """
    A Model implementation that uses Ollama instead of AWS Bedrock.

    Usage:
        from src.models.ollama_model import OllamaModel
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

    def _format_tools(self, tools: Any) -> list:
        """Convert Strands tool definitions to Ollama format."""
        if not tools:
            return []

        formatted_tools = []
        for tool in tools:
            name = getattr(tool, 'name', None) or tool.get('name', 'unknown')
            description = getattr(tool, 'description', None) or tool.get('description', '')

            parameters = getattr(tool, 'parameters', None) or tool.get('parameters', {})
            if not parameters:
                parameters = {"type": "object", "properties": {}}
            elif isinstance(parameters, dict) and "type" not in parameters:
                parameters = {"type": "object", "properties": parameters}

            formatted_tools.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": parameters,
                }
            })
        return formatted_tools

    def _invoke(self, messages: list[dict], **kwargs) -> dict:
        """Internal method for Strands framework compatibility."""
        import requests

        normalized_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if isinstance(content, list):
                text_parts = []
                for part in content:
                    if isinstance(part, dict) and "text" in part:
                        text_parts.append(part["text"])
                    elif isinstance(part, str):
                        text_parts.append(part)
                content = "\n".join(text_parts)
            elif not isinstance(content, str):
                content = str(content)

            normalized_messages.append({"role": role, "content": content})

        url = f"{self.base_url}/api/chat"

        tools = kwargs.get("tools")
        formatted_tools = self._format_tools(tools)

        payload = {
            "model": self.model,
            "messages": normalized_messages,
            "stream": False,
        }
        if formatted_tools:
            payload["tools"] = formatted_tools

        response = requests.post(url, json=payload, timeout=self.timeout)

        if response.status_code != 200:
            raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

        result = response.json()
        message = result.get("message", {})
        response_content = message.get("content", "")
        tool_calls = message.get("tool_calls", [])

        return {
            "content": [
                {"text": response_content}
            ],
            "tool_calls": tool_calls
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

        result = self._invoke(messages, max_tokens=max_tokens, temperature=temperature, **kwargs)
        return result["content"][0]["text"]

    async def stream(self, *args, **kwargs):
        """Streaming - yield chunks as they come."""
        messages = args[0] if args else kwargs.get('messages', [])

        result = self._invoke(messages, **kwargs)

        yield {
            "messageStart": {"role": "assistant"}
        }

        for i, block in enumerate(result["content"]):
            yield {
                "contentBlockStart": {
                    "contentBlockIndex": i,
                    "start": {}
                }
            }
            if "text" in block:
                yield {
                    "contentBlockDelta": {
                        "contentBlockIndex": i,
                        "delta": {"text": block["text"]}
                    }
                }
            elif "toolUse" in block:
                yield {
                    "contentBlockDelta": {
                        "contentBlockIndex": i,
                        "delta": {"toolUse": block["toolUse"]}
                    }
                }
            yield {
                "contentBlockStop": {"contentBlockIndex": i}
            }

        for j, tc in enumerate(result.get("tool_calls", []), start=len(result["content"])):
            yield {
                "contentBlockStart": {
                    "contentBlockIndex": j,
                    "start": {"toolUse": {"name": tc["name"], "toolUseId": tc["id"]}}
                }
            }
            yield {
                "contentBlockDelta": {
                    "contentBlockIndex": j,
                    "delta": {"toolUse": tc}
                }
            }
            yield {
                "contentBlockStop": {"contentBlockIndex": j}
            }

        yield {
            "messageStop": {"stopReason": "end_turn"}
        }

        yield {
            "metadata": {
                "usage": {"inputTokens": 0, "outputTokens": 0}
            }
        }

    def structured_output(self, prompt: str, **kwargs):
        """Structured output - delegate to regular call for now."""
        return self(prompt, **kwargs)

    def update_config(self, **kwargs):
        """Update model configuration."""
        pass

    def batch(self, prompts: list[str], **kwargs) -> list[str]:
        """Batch inference - not optimized for Ollama but implemented for compatibility."""
        return [self(p, **kwargs) for p in prompts]
