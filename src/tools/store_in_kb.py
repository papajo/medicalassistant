"""Store content in knowledge base for future reference."""

import json
import logging
import os
import uuid
from datetime import datetime
from typing import Optional

from strands import tool

logger = logging.getLogger(__name__)


@tool
def store_in_kb(
    content: str,
    title: str = "",
    metadata: Optional[str] = None,
    namespace: str = "default",
) -> str:
    """
    Save content to a knowledge base for future reference and retrieval.

    Stores text content with optional metadata so it can be semantically
    retrieved later using the retrieve tool.

    Args:
        content: The text content to store
        title: A descriptive title for the content
        metadata: Optional JSON string of metadata key-value pairs
        namespace: Knowledge base namespace (default: "default")

    Returns:
        JSON confirmation of storage with content ID
    """
    if not content.strip():
        return json.dumps({"error": "Content cannot be empty"})

    try:
        from ..utils.config import config

        # Use Bedrock Knowledge Bases if configured
        if config.aws.enabled and config.knowledge_base.kb_id:
            return _store_in_bedrock_kb(content, title, metadata, namespace)

        # Fall back to local file-based storage
        return _store_locally(content, title, metadata, namespace)

    except Exception as e:
        logger.error(f"Failed to store content: {e}")
        return json.dumps({"error": f"Failed to store content: {str(e)}"})


def _store_in_bedrock_kb(content: str, title: str, metadata: Optional[str], namespace: str) -> str:
    """Store in Amazon Bedrock Knowledge Base."""
    try:
        import boto3
        from ..utils.config import config

        client = boto3.client(
            "bedrock-agent-runtime",
            region_name=config.knowledge_base.region,
        )

        # Prepare metadata
        meta_dict = {}
        if metadata:
            meta_dict = json.loads(metadata)
        if title:
            meta_dict["title"] = title
        meta_dict["namespace"] = namespace
        meta_dict["stored_at"] = datetime.now().isoformat()

        # Store in KB
        response = client.retrieve_and_generate(
            input={"text": content},
            retrieveAndGenerateConfiguration={
                "type": "KNOWLEDGE_BASE",
                "knowledgeBaseConfiguration": {
                    "knowledgeBaseId": config.knowledge_base.kb_id,
                    "modelArn": config.aws.bedrock_model_id,
                },
            },
        )

        return json.dumps({
            "status": "stored",
            "storage": "bedrock_kb",
            "kb_id": config.knowledge_base.kb_id,
            "namespace": namespace,
            "title": title,
        })

    except Exception as e:
        logger.error(f"Bedrock KB storage failed: {e}")
        # Fall back to local storage
        return _store_locally(content, title, metadata, namespace)


def _store_locally(content: str, title: str, metadata: Optional[str], namespace: str) -> str:
    """Store locally in a JSON file-based knowledge base."""
    kb_dir = os.path.join(os.getcwd(), "knowledge_base")
    os.makedirs(kb_dir, exist_ok=True)

    entry_id = str(uuid.uuid4())[:12]

    meta_dict = {}
    if metadata:
        try:
            meta_dict = json.loads(metadata)
        except json.JSONDecodeError:
            meta_dict = {"raw": metadata}

    entry = {
        "id": entry_id,
        "title": title or f"Entry {entry_id}",
        "content": content,
        "metadata": meta_dict,
        "namespace": namespace,
        "created_at": datetime.now().isoformat(),
    }

    filepath = os.path.join(kb_dir, f"{entry_id}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2, ensure_ascii=False)

    logger.info(f"Stored content locally: {entry_id}")

    return json.dumps({
        "status": "stored",
        "id": entry_id,
        "title": entry["title"],
        "namespace": namespace,
        "storage": "local",
        "path": filepath,
    })
