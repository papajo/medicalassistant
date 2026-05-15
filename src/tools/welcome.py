"""Welcome tool for managing the Strands Agent Builder welcome text."""

import json
import logging
import os
from typing import Optional

from strands import tool

logger = logging.getLogger(__name__)

DEFAULT_WELCOME = """Medical Document Processing Assistant
=====================================
AI-powered medical document processing with standardized coding (ICD-10, RxNorm, SNOMED CT).

Type your request or select from the menu options."""


@tool
def welcome(action: str = "show", text: str = "") -> str:
    """
    Manage the welcome text displayed when the agent starts.

    Args:
        action: Action to perform - "show", "set", "reset"
        text: New welcome text (for "set" action)

    Returns:
        JSON with the current welcome text or confirmation
    """
    welcome_file = os.path.join(os.getcwd(), ".welcome_text")

    try:
        if action == "show":
            if os.path.exists(welcome_file):
                with open(welcome_file, "r", encoding="utf-8") as f:
                    current_text = f.read()
            else:
                current_text = DEFAULT_WELCOME
            return json.dumps({"action": "show", "text": current_text})

        elif action == "set":
            if not text.strip():
                return json.dumps({"error": "Text is required for 'set' action"})
            with open(welcome_file, "w", encoding="utf-8") as f:
                f.write(text)
            return json.dumps({"action": "set", "text": text, "status": "updated"})

        elif action == "reset":
            if os.path.exists(welcome_file):
                os.remove(welcome_file)
            return json.dumps({"action": "reset", "text": DEFAULT_WELCOME, "status": "reset"})

        else:
            return json.dumps({"error": f"Unknown action: {action}. Use 'show', 'set', or 'reset'."})

    except Exception as e:
        logger.error(f"Welcome tool error: {e}")
        return json.dumps({"error": f"Welcome tool failed: {str(e)}"})
