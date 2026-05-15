"""Tests for agent capability tools."""

import pytest


class TestAgentToolsImport:
    """Test that agent tools can be imported from strands_tools."""

    def test_import_agent_graph(self):
        from src.tools.agent_tools import agent_graph
        assert agent_graph is not None

    def test_import_think(self):
        from src.tools.agent_tools import think
        assert think is not None

    def test_import_swarm(self):
        from src.tools.agent_tools import swarm
        assert swarm is not None

    def test_import_workflow(self):
        from src.tools.agent_tools import workflow
        assert workflow is not None

    def test_import_load_tool(self):
        from src.tools.agent_tools import load_tool
        assert load_tool is not None

    def test_import_use_agent(self):
        from src.tools.agent_tools import use_agent
        assert use_agent is not None

    def test_agent_tools_list(self):
        from src.tools.agent_tools import AGENT_TOOLS
        assert len(AGENT_TOOLS) >= 6

    def test_all_tools_callable(self):
        from src.tools.agent_tools import AGENT_TOOLS
        for tool in AGENT_TOOLS:
            assert callable(tool)
