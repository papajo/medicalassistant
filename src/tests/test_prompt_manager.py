"""Tests for the prompt manager."""

import pytest
import tempfile
import os

from src.utils.prompt_manager import PromptManager, SystemPrompt


@pytest.fixture
def manager():
    """Create a fresh prompt manager for each test."""
    return PromptManager()


class TestPromptManager:
    """Test PromptManager operations."""

    def test_defaults_registered(self, manager):
        prompts = manager.list_prompts()
        names = [p["name"] for p in prompts]
        assert "medical_document" in names
        assert "general" in names

    def test_get_medical_prompt(self, manager):
        prompt = manager.get("medical_document")
        assert prompt is not None
        assert prompt.name == "medical_document"
        assert "Medical Document Processing" in prompt.prompt

    def test_get_general_prompt(self, manager):
        prompt = manager.get("general")
        assert prompt is not None
        assert "helpful AI assistant" in prompt.prompt

    def test_get_prompt_text(self, manager):
        text = manager.get_prompt_text("medical_document")
        assert "ICD-10" in text

    def test_get_prompt_text_fallback(self, manager):
        text = manager.get_prompt_text("nonexistent")
        assert "helpful AI assistant" in text

    def test_register_custom(self, manager):
        custom = SystemPrompt(
            name="custom",
            prompt="Custom prompt text",
            description="A custom prompt",
            tools_hint=["tool1"],
        )
        manager.register(custom)
        assert manager.get("custom").prompt == "Custom prompt text"

    def test_list_prompts_metadata(self, manager):
        prompts = manager.list_prompts()
        for p in prompts:
            assert "name" in p
            assert "description" in p
            assert "tools_hint" in p

    def test_load_from_file(self, manager):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("Test prompt content from file")
            f.flush()
            try:
                prompt = manager.load_from_file(f.name)
                assert prompt is not None
                assert prompt.name == os.path.splitext(os.path.basename(f.name))[0]
                assert "Test prompt content" in prompt.prompt
                assert manager.get(prompt.name) is not None
            finally:
                os.unlink(f.name)

    def test_load_from_file_with_frontmatter(self, manager):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("---\ndescription: Test desc\ntools: tool1, tool2\n---\nPrompt body here")
            f.flush()
            try:
                prompt = manager.load_from_file(f.name)
                assert prompt is not None
                assert prompt.description == "Test desc"
                assert prompt.tools_hint == ["tool1", "tool2"]
                assert "Prompt body here" in prompt.prompt
            finally:
                os.unlink(f.name)

    def test_load_from_nonexistent_file(self, manager):
        result = manager.load_from_file("/nonexistent/path.md")
        assert result is None
