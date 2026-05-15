#!/usr/bin/env python3
"""Medical Document Processing Assistant - Main CLI Entry Point."""

import os
import sys
import logging

# Ensure src/ is in the path for relative imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
from strands import Agent
from strands_tools import file_read

from src.models.ollama_model import OllamaModel
from src.tools.document_processor import process_document
from src.tools.medical_coding_tools import (
    get_icd, get_rx, get_snomed,
    link_icd, link_rx, link_snomed,
)
from src.tools.strand import strand
from src.tools.store_in_kb import store_in_kb
from src.tools.welcome import welcome
from src.tools.registry import tool_registry
from src.tools.utility_tools import UTILITY_TOOLS
from src.tools.agent_tools import AGENT_TOOLS
from src.tools.knowledge_tools import KNOWLEDGE_TOOLS
from src.tools.specialized_tools import SPECIALIZED_TOOLS
from src.utils.prompt_manager import prompt_manager
from src.cli import MedicalCLI

load_dotenv()

logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def build_agent_tools():
    """Build the complete tool list and register them."""
    # Medical coding tools (custom)
    medical_tools = [
        process_document, get_icd, get_rx, get_snomed,
        link_icd, link_rx, link_snomed,
    ]

    # Custom tools
    custom_tools = [strand, store_in_kb, welcome]

    # Built-in strands tool
    builtin_tools = [file_read]

    # Register all tools by category
    for tool in medical_tools:
        tool_registry.register(tool, category="medical_coding")
    for tool in custom_tools:
        tool_registry.register(tool, category="custom")
    for tool in builtin_tools:
        tool_registry.register(tool, category="builtin")
    for tool in UTILITY_TOOLS:
        tool_registry.register(tool, category="utility")
    for tool in AGENT_TOOLS:
        tool_registry.register(tool, category="agent")
    for tool in KNOWLEDGE_TOOLS:
        tool_registry.register(tool, category="knowledge")
    for tool in SPECIALIZED_TOOLS:
        tool_registry.register(tool, category="specialized")

    # Combine all tools
    all_tools = medical_tools + custom_tools + builtin_tools
    all_tools += UTILITY_TOOLS + AGENT_TOOLS + KNOWLEDGE_TOOLS + SPECIALIZED_TOOLS

    logger.info(f"Loaded {len(all_tools)} tools")
    return all_tools


def main():
    """Main CLI interface."""
    # Build tools
    all_tools = build_agent_tools()

    # Create agent with full tool set
    system_prompt = prompt_manager.get_prompt_text("medical_document")
    medical_agent = Agent(
        model=OllamaModel(),
        system_prompt=system_prompt,
        tools=all_tools,
    )

    # Run interactive CLI
    cli = MedicalCLI(
        agent=medical_agent,
        registry=tool_registry,
        prompt_manager=prompt_manager,
    )
    cli.run_interactive()


if __name__ == "__main__":
    main()
