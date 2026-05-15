"""Tests for specialized tools."""

import pytest


class TestSpecializedToolsImport:
    """Test that specialized tools can be imported from strands_tools."""

    def test_import_generate_image(self):
        from src.tools.specialized_tools import generate_image
        assert generate_image is not None

    def test_import_image_reader(self):
        from src.tools.specialized_tools import image_reader
        assert image_reader is not None

    def test_import_nova_reels(self):
        from src.tools.specialized_tools import nova_reels
        assert nova_reels is not None

    def test_import_slack(self):
        from src.tools.specialized_tools import slack
        assert slack is not None

    def test_import_speak(self):
        from src.tools.specialized_tools import speak
        assert speak is not None

    def test_import_stop(self):
        from src.tools.specialized_tools import stop
        assert stop is not None

    def test_import_use_aws(self):
        from src.tools.specialized_tools import use_aws
        assert use_aws is not None

    def test_import_use_llm(self):
        from src.tools.specialized_tools import use_llm
        assert use_llm is not None

    def test_import_cron(self):
        from src.tools.specialized_tools import cron
        assert cron is not None

    def test_specialized_tools_list(self):
        from src.tools.specialized_tools import SPECIALIZED_TOOLS
        assert len(SPECIALIZED_TOOLS) >= 9

    def test_all_tools_callable(self):
        from src.tools.specialized_tools import SPECIALIZED_TOOLS
        for tool in SPECIALIZED_TOOLS:
            assert callable(tool)
