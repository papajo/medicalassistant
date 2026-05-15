"""Customizable system prompt management."""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class SystemPrompt:
    """System prompt configuration."""
    name: str
    prompt: str
    description: str = ""
    tools_hint: List[str] = field(default_factory=list)


# Default medical document processing prompt
MEDICAL_PROMPT = """You are a Medical Document Processing Assistant specialized in extracting and analyzing medical information from clinical documents.

Your tasks include:
1. Processing medical documents (PDFs, images) to extract text
2. Identifying key medical information: diagnoses, medications, treatments
3. Enriching the extracted information with standardized medical codes:
   - ICD-10 codes for diagnoses
   - RxNorm codes for medications
   - SNOMED CT codes for treatments

Provide clear, accurate, and structured information for healthcare professionals."""

GENERAL_PROMPT = """You are a helpful AI assistant with access to various tools.
Answer questions accurately and use tools when they can help provide better results."""


class PromptManager:
    """Manage customizable system prompts for specialized agents."""

    def __init__(self):
        self._prompts: Dict[str, SystemPrompt] = {}
        self._register_defaults()

    def _register_defaults(self):
        """Register default prompts."""
        self.register(SystemPrompt(
            name="medical_document",
            prompt=MEDICAL_PROMPT,
            description="Default medical document processing",
            tools_hint=[
                "process_document", "get_icd", "get_rx", "get_snomed",
                "link_icd", "link_rx", "link_snomed"
            ]
        ))
        self.register(SystemPrompt(
            name="general",
            prompt=GENERAL_PROMPT,
            description="General purpose assistant"
        ))

    def register(self, prompt: SystemPrompt) -> None:
        """Register a system prompt."""
        self._prompts[prompt.name] = prompt
        logger.debug(f"Registered prompt: {prompt.name}")

    def get(self, name: str) -> Optional[SystemPrompt]:
        """Get a system prompt by name."""
        return self._prompts.get(name)

    def get_prompt_text(self, name: str) -> str:
        """Get just the prompt text by name. Falls back to general prompt."""
        prompt = self.get(name)
        if prompt:
            return prompt.prompt
        return GENERAL_PROMPT

    def load_from_file(self, path: str) -> Optional[SystemPrompt]:
        """Load a system prompt from a .md or .txt file.

        The file name (without extension) becomes the prompt name.
        """
        file_path = Path(path)
        if not file_path.is_file():
            logger.error(f"Prompt file not found: {path}")
            return None

        try:
            content = file_path.read_text(encoding="utf-8").strip()
            name = file_path.stem

            # Check for YAML-like frontmatter
            description = ""
            tools_hint = []
            prompt_text = content

            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = parts[1].strip()
                    prompt_text = parts[2].strip()

                    for line in frontmatter.split("\n"):
                        line = line.strip()
                        if line.startswith("description:"):
                            description = line.split(":", 1)[1].strip()
                        elif line.startswith("tools:"):
                            tools_str = line.split(":", 1)[1].strip()
                            tools_hint = [t.strip() for t in tools_str.split(",") if t.strip()]

            system_prompt = SystemPrompt(
                name=name,
                prompt=prompt_text,
                description=description or f"Loaded from {file_path.name}",
                tools_hint=tools_hint,
            )
            self.register(system_prompt)
            logger.info(f"Loaded prompt '{name}' from {path}")
            return system_prompt

        except Exception as e:
            logger.error(f"Failed to load prompt from {path}: {e}")
            return None

    def list_prompts(self) -> List[Dict[str, str]]:
        """List all registered prompts with their metadata."""
        return [
            {
                "name": p.name,
                "description": p.description,
                "tools_hint": ", ".join(p.tools_hint) if p.tools_hint else "",
            }
            for p in self._prompts.values()
        ]


# Global singleton
prompt_manager = PromptManager()
