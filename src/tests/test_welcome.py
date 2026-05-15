"""Tests for the welcome tool."""

import pytest
import json
import os
import tempfile

from src.tools.welcome import welcome, DEFAULT_WELCOME


@pytest.fixture(autouse=True)
def cleanup_welcome_file():
    """Remove .welcome_text file after each test."""
    yield
    welcome_file = os.path.join(os.getcwd(), ".welcome_text")
    if os.path.exists(welcome_file):
        os.remove(welcome_file)


class TestWelcomeTool:
    """Test welcome tool operations."""

    def test_show_default(self):
        result = json.loads(welcome("show"))
        assert result["action"] == "show"
        assert "Medical Document Processing" in result["text"]

    def test_set_and_show(self):
        result = json.loads(welcome("set", text="Custom welcome message"))
        assert result["action"] == "set"
        assert result["status"] == "updated"

        result = json.loads(welcome("show"))
        assert result["text"] == "Custom welcome message"

    def test_reset(self):
        welcome("set", text="Temporary")
        result = json.loads(welcome("reset"))
        assert result["action"] == "reset"
        assert result["status"] == "reset"
        assert "Medical Document Processing" in result["text"]

    def test_set_empty_text_returns_error(self):
        result = json.loads(welcome("set", text=""))
        assert "error" in result

    def test_set_whitespace_text_returns_error(self):
        result = json.loads(welcome("set", text="   "))
        assert "error" in result

    def test_invalid_action(self):
        result = json.loads(welcome("invalid"))
        assert "error" in result

    def test_default_welcome_constant(self):
        assert "Medical Document Processing" in DEFAULT_WELCOME
        assert "ICD-10" in DEFAULT_WELCOME
