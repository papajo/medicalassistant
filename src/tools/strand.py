"""Strand tool for creating nested agent instances with specialized capabilities."""

import json
import logging
from typing import Optional

from strands import Agent, tool

logger = logging.getLogger(__name__)


@tool
def strand(
    prompt: str,
    system_prompt: str = "",
    tools: str = "",
) -> str:
    """
    Create a nested agent instance with specialized capabilities.

    This tool spawns a new Agent with its own system prompt and tool set,
    allowing for delegated sub-tasks with focused expertise.

    Args:
        prompt: The task/prompt for the nested agent to execute
        system_prompt: Custom system prompt for the nested agent (optional)
        tools: Comma-separated list of tool names to make available (empty = inherit all)

    Returns:
        The nested agent's response as a string
    """
    try:
        from .registry import tool_registry

        # Parse tool names
        selected_tools = None
        if tools.strip():
            tool_names = [t.strip() for t in tools.split(",") if t.strip()]
            selected_tools = []
            for name in tool_names:
                tool_obj = tool_registry.get(name)
                if tool_obj:
                    selected_tools.append(tool_obj)
                else:
                    logger.warning(f"Tool '{name}' not found in registry, skipping")

        # Use default system prompt if none provided
        if not system_prompt.strip():
            system_prompt = "You are a helpful assistant. Complete the given task accurately."

        # Create nested agent
        agent_kwargs = {
            "system_prompt": system_prompt,
        }
        if selected_tools:
            agent_kwargs["tools"] = selected_tools

        nested_agent = Agent(**agent_kwargs)
        response = nested_agent(prompt)

        return json.dumps({
            "status": "success",
            "response": str(response),
            "tools_used": [t.__name__ for t in selected_tools] if selected_tools else "all",
        })

    except Exception as e:
        logger.error(f"Strand tool error: {e}")
        return json.dumps({
            "status": "error",
            "error": str(e),
        })
