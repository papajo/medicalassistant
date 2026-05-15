"""Tests for knowledge and memory tools."""

import pytest


class TestKnowledgeToolsImport:
    """Test that knowledge tools can be imported from strands_tools."""

    def test_import_memory(self):
        from src.tools.knowledge_tools import memory
        assert memory is not None

    def test_import_retrieve(self):
        from src.tools.knowledge_tools import retrieve
        assert retrieve is not None

    def test_import_journal(self):
        from src.tools.knowledge_tools import journal
        assert journal is not None

    def test_knowledge_tools_list(self):
        from src.tools.knowledge_tools import KNOWLEDGE_TOOLS
        assert len(KNOWLEDGE_TOOLS) >= 3

    def test_all_tools_callable(self):
        from src.tools.knowledge_tools import KNOWLEDGE_TOOLS
        for tool in KNOWLEDGE_TOOLS:
            assert callable(tool)
