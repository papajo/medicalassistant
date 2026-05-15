"""Tests for utility tools integration."""

import pytest


class TestUtilityToolsImport:
    """Test that utility tools can be imported from strands_tools."""

    def test_import_calculator(self):
        from src.tools.utility_tools import calculator
        assert calculator is not None

    def test_import_current_time(self):
        from src.tools.utility_tools import current_time
        assert current_time is not None

    def test_import_http_request(self):
        from src.tools.utility_tools import http_request
        assert http_request is not None

    def test_import_shell(self):
        from src.tools.utility_tools import shell
        assert shell is not None

    def test_import_python_repl(self):
        from src.tools.utility_tools import python_repl
        assert python_repl is not None

    def test_import_editor(self):
        from src.tools.utility_tools import editor
        assert editor is not None

    def test_import_environment(self):
        from src.tools.utility_tools import environment
        assert environment is not None

    def test_utility_tools_list(self):
        from src.tools.utility_tools import UTILITY_TOOLS
        assert len(UTILITY_TOOLS) >= 7

    def test_all_tools_callable(self):
        from src.tools.utility_tools import UTILITY_TOOLS
        for tool in UTILITY_TOOLS:
            assert callable(tool)
