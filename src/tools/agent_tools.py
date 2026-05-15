"""Agent capability tools - imports and registers strands_tools agent tools."""

import logging
from typing import List, Any

logger = logging.getLogger(__name__)

# Import agent capability tools from strands_tools
try:
    from strands_tools.agent_graph import agent_graph
except ImportError:
    agent_graph = None
    logger.warning("agent_graph tool not available")

try:
    from strands_tools.think import think
except ImportError:
    think = None
    logger.warning("think tool not available")

try:
    from strands_tools.swarm import swarm
except ImportError:
    swarm = None
    logger.warning("swarm tool not available")

try:
    from strands_tools.workflow import workflow
except ImportError:
    workflow = None
    logger.warning("workflow tool not available")

try:
    from strands_tools.load_tool import load_tool
except ImportError:
    load_tool = None
    logger.warning("load_tool tool not available")

try:
    from strands_tools.use_agent import use_agent
except ImportError:
    use_agent = None
    logger.warning("use_agent tool not available")


def get_agent_tools() -> List[Any]:
    """Get all available agent capability tools."""
    tools = []
    for tool in [agent_graph, think, swarm, workflow, load_tool, use_agent]:
        if tool is not None:
            tools.append(tool)
    return tools


AGENT_TOOLS = get_agent_tools()
