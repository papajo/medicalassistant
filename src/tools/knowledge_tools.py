"""Knowledge and memory tools - imports and registers strands_tools knowledge tools."""

import logging
from typing import List, Any

logger = logging.getLogger(__name__)

# Import knowledge tools from strands_tools
try:
    from strands_tools.memory import memory
except ImportError:
    memory = None
    logger.warning("memory tool not available")

try:
    from strands_tools.retrieve import retrieve
except ImportError:
    retrieve = None
    logger.warning("retrieve tool not available")

try:
    from strands_tools.journal import journal
except ImportError:
    journal = None
    logger.warning("journal tool not available")


def get_knowledge_tools() -> List[Any]:
    """Get all available knowledge tools."""
    tools = []
    for tool in [memory, retrieve, journal]:
        if tool is not None:
            tools.append(tool)
    return tools


KNOWLEDGE_TOOLS = get_knowledge_tools()
