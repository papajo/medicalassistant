"""Configuration management for medical document processing."""

import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AWSConfig:
    """AWS configuration for Bedrock."""
    access_key_id: str = field(default_factory=lambda: os.getenv("AWS_ACCESS_KEY_ID", ""))
    secret_access_key: str = field(default_factory=lambda: os.getenv("AWS_SECRET_ACCESS_KEY", ""))
    region: str = field(default_factory=lambda: os.getenv("AWS_REGION", "us-east-1"))
    bedrock_model_id: str = field(default_factory=lambda: os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0"))


@dataclass
class APIConfig:
    """External API configurations."""
    icd10_api_url: str = "https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search"
    rxnorm_api_url: str = "https://rxnav.nlm.nih.gov/REST/rxcui"
    rxnorm_info_url: str = "https://rxnav.nlm.nih.gov/REST/rxcui/{rxcui}/allrelated"
    snomed_api_url: str = "https://browser.ihtsdotools.org/snowstorm/snomed-ct/MAIN/concepts"
    snomed_browser_url: str = "https://browser.ihtsdotools.org/?perspective=full&edition=MAIN/SNOMEDCT-US/2025-03-01&languages=en"


@dataclass
class ProcessingConfig:
    """Document processing configuration."""
    max_file_size_mb: int = 50
    max_text_length: int = 10000
    supported_formats: tuple = field(default_factory=lambda: (".pdf", ".jpg", ".jpeg", ".png", ".tiff", ".bmp"))
    bedrock_max_tokens_doc: int = 4096
    bedrock_max_tokens_structured: int = 2048
    bedrock_temperature: float = 0.1


@dataclass
class AppConfig:
    """Main application configuration."""
    aws: AWSConfig = field(default_factory=AWSConfig)
    api: APIConfig = field(default_factory=APIConfig)
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load configuration from environment variables."""
        return cls(
            aws=AWSConfig(),
            api=APIConfig(),
            processing=ProcessingConfig()
        )


config = AppConfig.from_env()
