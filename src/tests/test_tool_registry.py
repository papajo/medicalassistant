"""Tests for the tool registry."""

import pytest
import json
from unittest.mock import MagicMock

from src.tools.registry import ToolRegistry


@pytest.fixture
def registry():
    """Create a fresh registry for each test."""
    return ToolRegistry()


def make_mock_tool(name: str):
    """Create a mock tool with a __name__ attribute."""
    tool = MagicMock()
    tool.__name__ = name
    tool.__doc__ = f"Mock tool: {name}"
    return tool


class TestToolRegistry:
    """Test ToolRegistry operations."""

    def test_register_and_get(self, registry):
        tool = make_mock_tool("test_tool")
        registry.register(tool, category="test")
        assert registry.get("test_tool") is tool

    def test_register_default_category(self, registry):
        tool = make_mock_tool("my_tool")
        registry.register(tool)
        assert "general" in registry.get_categories()
        assert "my_tool" in registry.list_by_category("general")

    def test_list_tools_sorted(self, registry):
        registry.register(make_mock_tool("beta"))
        registry.register(make_mock_tool("alpha"))
        registry.register(make_mock_tool("gamma"))
        assert registry.list_tools() == ["alpha", "beta", "gamma"]

    def test_list_by_category(self, registry):
        registry.register(make_mock_tool("a"), category="cat1")
        registry.register(make_mock_tool("b"), category="cat1")
        registry.register(make_mock_tool("c"), category="cat2")
        assert sorted(registry.list_by_category("cat1")) == ["a", "b"]
        assert registry.list_by_category("cat2") == ["c"]

    def test_get_categories(self, registry):
        registry.register(make_mock_tool("a"), category="x")
        registry.register(make_mock_tool("b"), category="y")
        assert sorted(registry.get_categories()) == ["x", "y"]

    def test_get_all(self, registry):
        t1 = make_mock_tool("t1")
        t2 = make_mock_tool("t2")
        registry.register(t1)
        registry.register(t2)
        all_tools = registry.get_all()
        assert t1 in all_tools
        assert t2 in all_tools

    def test_get_all_dict(self, registry):
        t1 = make_mock_tool("t1")
        registry.register(t1)
        d = registry.get_all_dict()
        assert "t1" in d
        assert d["t1"] is t1

    def test_unregister(self, registry):
        registry.register(make_mock_tool("to_remove"))
        assert registry.unregister("to_remove") is True
        assert registry.get("to_remove") is None
        assert "to_remove" not in registry.list_tools()

    def test_unregister_nonexistent(self, registry):
        assert registry.unregister("nope") is False

    def test_len(self, registry):
        assert len(registry) == 0
        registry.register(make_mock_tool("a"))
        registry.register(make_mock_tool("b"))
        assert len(registry) == 2

    def test_contains(self, registry):
        registry.register(make_mock_tool("exists"))
        assert "exists" in registry
        assert "nope" not in registry

    def test_duplicate_register_idempotent(self, registry):
        tool = make_mock_tool("dup")
        registry.register(tool, category="cat")
        registry.register(tool, category="cat")
        assert len(registry) == 1
        assert registry.list_by_category("cat").count("dup") == 1

    def test_get_nonexistent_returns_none(self, registry):
        assert registry.get("missing") is None
