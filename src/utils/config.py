"""Configuration management for medical document processing."""

import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


# =============================================================================
# LLM Provider Configuration
# =============================================================================

@dataclass
class OllamaConfig:
    """Ollama local LLM configuration."""
    base_url: str = field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b"))
    timeout: int = field(default_factory=lambda: int(os.getenv("OLLAMA_TIMEOUT", "120")))
    temperature: float = field(default_factory=lambda: float(os.getenv("OLLAMA_TEMPERATURE", "0.1")))
    max_tokens: int = field(default_factory=lambda: int(os.getenv("OLLAMA_MAX_TOKENS", "2048")))


@dataclass
class HuggingFaceConfig:
    """HuggingFace Inference API configuration."""
    token: Optional[str] = field(default_factory=lambda: os.getenv("HUGGINGFACE_TOKEN"))
    model: str = field(default_factory=lambda: os.getenv("HF_MODEL", "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract"))
    timeout: int = field(default_factory=lambda: int(os.getenv("HF_TIMEOUT", "60")))
    # Free tier: 1000 requests/month
    max_retries: int = 3


@dataclass
class AWSConfig:
    """AWS configuration for Bedrock (disabled by default)."""
    access_key_id: str = field(default_factory=lambda: os.getenv("AWS_ACCESS_KEY_ID", ""))
    secret_access_key: str = field(default_factory=lambda: os.getenv("AWS_SECRET_ACCESS_KEY", ""))
    region: str = field(default_factory=lambda: os.getenv("AWS_REGION", "us-east-1"))
    bedrock_model_id: str = field(default_factory=lambda: os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0"))
    enabled: bool = field(default_factory=lambda: os.getenv("AWS_ENABLED", "false").lower() == "true")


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
class KnowledgeBaseConfig:
    """Knowledge base configuration for memory/store_in_kb tools."""
    kb_id: Optional[str] = field(default_factory=lambda: os.getenv("KB_ID"))
    region: str = field(default_factory=lambda: os.getenv("KB_REGION", "us-east-1"))


@dataclass
class SlackConfig:
    """Slack integration configuration."""
    bot_token: Optional[str] = field(default_factory=lambda: os.getenv("SLACK_BOT_TOKEN"))
    app_token: Optional[str] = field(default_factory=lambda: os.getenv("SLACK_APP_TOKEN"))
    signing_secret: Optional[str] = field(default_factory=lambda: os.getenv("SLACK_SIGNING_SECRET"))


@dataclass
class ToolConfig:
    """Tool loading and registry configuration."""
    tools_dir: str = field(default_factory=lambda: os.getenv("TOOLS_DIR", "tools"))
    auto_load: bool = field(default_factory=lambda: os.getenv("TOOLS_AUTO_LOAD", "true").lower() == "true")


@dataclass
class AppConfig:
    """Main application configuration."""
    llm_provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "ollama"))
    ollama: OllamaConfig = field(default_factory=OllamaConfig)
    huggingface: HuggingFaceConfig = field(default_factory=HuggingFaceConfig)
    aws: AWSConfig = field(default_factory=AWSConfig)
    api: APIConfig = field(default_factory=APIConfig)
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    knowledge_base: KnowledgeBaseConfig = field(default_factory=KnowledgeBaseConfig)
    slack: SlackConfig = field(default_factory=SlackConfig)
    tool: ToolConfig = field(default_factory=ToolConfig)

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load configuration from environment variables."""
        return cls(
            llm_provider=os.getenv("LLM_PROVIDER", "ollama"),
            ollama=OllamaConfig(),
            huggingface=HuggingFaceConfig(),
            aws=AWSConfig(),
            api=APIConfig(),
            processing=ProcessingConfig(),
            knowledge_base=KnowledgeBaseConfig(),
            slack=SlackConfig(),
            tool=ToolConfig(),
        )


config = AppConfig.from_env()
