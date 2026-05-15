"""Tests for the store_in_kb tool."""

import pytest
import json
import os
import shutil

from src.tools.store_in_kb import store_in_kb


@pytest.fixture(autouse=True)
def cleanup_kb_dir():
    """Remove knowledge_base directory after each test."""
    yield
    kb_dir = os.path.join(os.getcwd(), "knowledge_base")
    if os.path.exists(kb_dir):
        shutil.rmtree(kb_dir)


class TestStoreInKB:
    """Test store_in_kb tool operations."""

    def test_store_basic(self):
        result = json.loads(store_in_kb("Test content", title="Test Entry"))
        assert result["status"] == "stored"
        assert result["storage"] == "local"
        assert "id" in result
        assert result["title"] == "Test Entry"

    def test_store_creates_directory(self):
        store_in_kb("Content")
        kb_dir = os.path.join(os.getcwd(), "knowledge_base")
        assert os.path.exists(kb_dir)

    def test_store_creates_file(self):
        result = json.loads(store_in_kb("File content", title="File Test"))
        entry_id = result["id"]
        filepath = os.path.join(os.getcwd(), "knowledge_base", f"{entry_id}.json")
        assert os.path.exists(filepath)

        with open(filepath, "r") as f:
            data = json.load(f)
        assert data["content"] == "File content"
        assert data["title"] == "File Test"

    def test_store_with_metadata(self):
        metadata = json.dumps({"source": "test", "priority": "high"})
        result = json.loads(store_in_kb("Content", metadata=metadata))
        assert result["status"] == "stored"

        entry_id = result["id"]
        filepath = os.path.join(os.getcwd(), "knowledge_base", f"{entry_id}.json")
        with open(filepath, "r") as f:
            data = json.load(f)
        assert data["metadata"]["source"] == "test"

    def test_store_with_namespace(self):
        result = json.loads(store_in_kb("Content", namespace="medical"))
        assert result["namespace"] == "medical"

    def test_store_empty_content_returns_error(self):
        result = json.loads(store_in_kb(""))
        assert "error" in result

    def test_store_whitespace_content_returns_error(self):
        result = json.loads(store_in_kb("   "))
        assert "error" in result

    def test_store_multiple_entries(self):
        r1 = json.loads(store_in_kb("First"))
        r2 = json.loads(store_in_kb("Second"))
        assert r1["id"] != r2["id"]

        kb_dir = os.path.join(os.getcwd(), "knowledge_base")
        files = [f for f in os.listdir(kb_dir) if f.endswith(".json")]
        assert len(files) == 2
