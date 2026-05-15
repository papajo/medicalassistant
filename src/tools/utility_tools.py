"""Utility tools integration - imports and registers strands_tools utilities."""

import logging
from typing import List, Any

logger = logging.getLogger(__name__)

# Import all utility tools from strands_tools
try:
    from strands_tools.calculator import calculator
except ImportError:
    calculator = None
    logger.warning("calculator tool not available")

try:
    from strands_tools.current_time import current_time
except ImportError:
    current_time = None
    logger.warning("current_time tool not available")

try:
    from strands_tools.http_request import http_request
except ImportError:
    http_request = None
    logger.warning("http_request tool not available")

try:
    from strands_tools.shell import shell
except ImportError:
    shell = None
    logger.warning("shell tool not available")

try:
    from strands_tools.python_repl import python_repl
except ImportError:
    python_repl = None
    logger.warning("python_repl tool not available")

try:
    from strands_tools.editor import editor
except ImportError:
    editor = None
    logger.warning("editor tool not available")

try:
    from strands_tools.environment import environment
except ImportError:
    environment = None
    logger.warning("environment tool not available")


def get_utility_tools() -> List[Any]:
    """Get all available utility tools."""
    tools = []
    for tool in [calculator, current_time, http_request, shell, python_repl, editor, environment]:
        if tool is not None:
            tools.append(tool)
    return tools


UTILITY_TOOLS = get_utility_tools()
