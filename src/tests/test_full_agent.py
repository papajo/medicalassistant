"""Tests for full agent integration with all tools."""

import pytest
from unittest.mock import MagicMock, patch

from src.tools.registry import ToolRegistry
from src.tools.utility_tools import UTILITY_TOOLS
from src.tools.agent_tools import AGENT_TOOLS
from src.tools.knowledge_tools import KNOWLEDGE_TOOLS
from src.tools.specialized_tools import SPECIALIZED_TOOLS
from src.tools.document_processor import process_document
from src.tools.medical_coding_tools import get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed
from src.tools.strand import strand
from src.tools.store_in_kb import store_in_kb
from src.tools.welcome import welcome
from strands_tools import file_read


class TestFullAgent:
    """Test full agent setup with all tools."""

    def test_all_tool_categories_present(self):
        """Verify all tool categories have at least one tool."""
        assert len(UTILITY_TOOLS) >= 7
        assert len(AGENT_TOOLS) >= 6
        assert len(KNOWLEDGE_TOOLS) >= 3
        assert len(SPECIALIZED_TOOLS) >= 9

    def test_medical_tools_importable(self):
        """Verify all medical coding tools are importable."""
        assert callable(process_document)
        assert callable(get_icd)
        assert callable(get_rx)
        assert callable(get_snomed)
        assert callable(link_icd)
        assert callable(link_rx)
        assert callable(link_snomed)

    def test_custom_tools_importable(self):
        """Verify all custom tools are importable."""
        assert callable(strand)
        assert callable(store_in_kb)
        assert callable(welcome)

    def test_registry_populates_correctly(self):
        """Verify the registry can hold all tools."""
        registry = ToolRegistry()

        medical_tools = [process_document, get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed]
        custom_tools = [strand, store_in_kb, welcome]

        for t in medical_tools:
            registry.register(t, category="medical_coding")
        for t in custom_tools:
            registry.register(t, category="custom")
        for t in UTILITY_TOOLS:
            registry.register(t, category="utility")
        for t in AGENT_TOOLS:
            registry.register(t, category="agent")
        for t in KNOWLEDGE_TOOLS:
            registry.register(t, category="knowledge")
        for t in SPECIALIZED_TOOLS:
            registry.register(t, category="specialized")

        # Should have at least 27+ tools (some may overlap)
        assert len(registry) >= 27

        # All categories should be present
        categories = registry.get_categories()
        assert "medical_coding" in categories
        assert "custom" in categories
        assert "utility" in categories
        assert "agent" in categories
        assert "knowledge" in categories
        assert "specialized" in categories

    def test_total_tool_count(self):
        """Verify we have 27+ tools total."""
        all_tools = (
            [process_document, get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed]
            + [strand, store_in_kb, welcome]
            + [file_read]
            + UTILITY_TOOLS + AGENT_TOOLS + KNOWLEDGE_TOOLS + SPECIALIZED_TOOLS
        )
        # Should be at least 27 (some tools may not be available)
        assert len(all_tools) >= 27

    def test_agent_constructible(self):
        """Verify an Agent can be constructed with all tools."""
        from strands import Agent
        from src.models.ollama_model import OllamaModel

        all_tools = (
            [process_document, get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed]
            + [strand, store_in_kb, welcome]
            + [file_read]
            + UTILITY_TOOLS + AGENT_TOOLS + KNOWLEDGE_TOOLS + SPECIALIZED_TOOLS
        )

        # This should not raise
        agent = Agent(
            model=OllamaModel(),
            system_prompt="Test prompt",
            tools=all_tools,
        )
        assert agent is not None
