"""Tests for configuration module."""

import pytest
from src.utils.config import AWSConfig, APIConfig, ProcessingConfig, AppConfig


class TestAWSConfig:
    def test_default_values(self):
        config = AWSConfig()
        assert config.region == "us-east-1"
        assert "claude-3-sonnet" in config.bedrock_model_id


class TestAPIConfig:
    def test_icd10_api_url(self):
        config = APIConfig()
        assert "clinicaltables.nlm.nih.gov" in config.icd10_api_url


class TestProcessingConfig:
    def test_default_values(self):
        config = ProcessingConfig()
        assert config.max_file_size_mb == 50
        assert config.bedrock_temperature == 0.1


class TestAppConfig:
    def test_from_env_creates_config(self):
        config = AppConfig.from_env()
        assert isinstance(config.aws, AWSConfig)
        assert isinstance(config.api, APIConfig)
        assert isinstance(config.processing, ProcessingConfig)
