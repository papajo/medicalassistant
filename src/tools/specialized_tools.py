"""Specialized tools - imports and registers strands_tools specialized tools."""

import logging
from typing import List, Any

logger = logging.getLogger(__name__)

# Import specialized tools from strands_tools
try:
    from strands_tools.generate_image import generate_image
except ImportError:
    generate_image = None
    logger.warning("generate_image tool not available")

try:
    from strands_tools.image_reader import image_reader
except ImportError:
    image_reader = None
    logger.warning("image_reader tool not available")

try:
    from strands_tools.nova_reels import nova_reels
except ImportError:
    nova_reels = None
    logger.warning("nova_reels tool not available")

try:
    from strands_tools.slack import slack
except ImportError:
    slack = None
    logger.warning("slack tool not available")

try:
    from strands_tools.speak import speak
except ImportError:
    speak = None
    logger.warning("speak tool not available")

try:
    from strands_tools.stop import stop
except ImportError:
    stop = None
    logger.warning("stop tool not available")

try:
    from strands_tools.use_aws import use_aws
except ImportError:
    use_aws = None
    logger.warning("use_aws tool not available")

try:
    from strands_tools.use_llm import use_llm
except ImportError:
    use_llm = None
    logger.warning("use_llm tool not available")

try:
    from strands_tools.cron import cron
except ImportError:
    cron = None
    logger.warning("cron tool not available")


def get_specialized_tools() -> List[Any]:
    """Get all available specialized tools."""
    tools = []
    for tool in [generate_image, image_reader, nova_reels, slack, speak, stop, use_aws, use_llm, cron]:
        if tool is not None:
            tools.append(tool)
    return tools


SPECIALIZED_TOOLS = get_specialized_tools()
