"""Tool registry for dynamic tool management."""

import importlib
import importlib.util
import logging
import os
from pathlib import Path
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for managing tools with dynamic loading and hot-reload support."""

    def __init__(self):
        self._tools: Dict[str, Any] = {}
        self._tool_modules: Dict[str, str] = {}  # tool_name -> module_path
        self._categories: Dict[str, List[str]] = {}  # category -> [tool_names]

    def register(self, tool: Any, category: str = "general") -> None:
        """Register a tool."""
        name = getattr(tool, '__name__', None) or getattr(tool, 'name', str(tool))
        self._tools[name] = tool
        if category not in self._categories:
            self._categories[category] = []
        if name not in self._categories[category]:
            self._categories[category].append(name)
        logger.debug(f"Registered tool: {name} (category: {category})")

    def get(self, name: str) -> Optional[Any]:
        """Get a registered tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[str]:
        """List all registered tool names."""
        return sorted(self._tools.keys())

    def list_by_category(self, category: str) -> List[str]:
        """List tools in a category."""
        return self._categories.get(category, [])

    def get_categories(self) -> List[str]:
        """List all categories."""
        return sorted(self._categories.keys())

    def get_all(self) -> List[Any]:
        """Get all registered tools as a list."""
        return list(self._tools.values())

    def get_all_dict(self) -> Dict[str, Any]:
        """Get all registered tools as a dict."""
        return dict(self._tools)

    def load_from_module(self, module_path: str) -> List[str]:
        """Load tools from a Python module file.

        Args:
            module_path: Absolute path to a .py file

        Returns:
            List of tool names that were loaded
        """
        loaded = []
        try:
            spec = importlib.util.spec_from_file_location("_dynamic_tool_module", module_path)
            if spec is None or spec.loader is None:
                logger.error(f"Could not load module spec from {module_path}")
                return loaded

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Scan for @tool decorated functions (they have __tool__ attribute or are callable with __name__)
            for attr_name in dir(module):
                if attr_name.startswith("_"):
                    continue
                attr = getattr(module, attr_name)
                if callable(attr) and hasattr(attr, '__name__'):
                    # Check if it's a tool (has the strands tool marker)
                    if hasattr(attr, '__wrapped__') or hasattr(attr, 'tool_name') or attr_name == getattr(attr, '__name__', None):
                        self.register(attr, category="dynamic")
                        loaded.append(attr.__name__)
                        self._tool_modules[attr.__name__] = module_path
                        logger.info(f"Dynamically loaded tool: {attr.__name__} from {module_path}")

        except Exception as e:
            logger.error(f"Failed to load tools from {module_path}: {e}")

        return loaded

    def load_from_directory(self, directory: str) -> List[str]:
        """Load all tools from a directory.

        Args:
            directory: Path to directory containing .py tool files

        Returns:
            List of tool names that were loaded
        """
        loaded = []
        dir_path = Path(directory)
        if not dir_path.is_dir():
            logger.error(f"Directory not found: {directory}")
            return loaded

        for py_file in sorted(dir_path.glob("*.py")):
            if py_file.name.startswith("_"):
                continue
            loaded.extend(self.load_from_module(str(py_file)))

        return loaded

    def unregister(self, name: str) -> bool:
        """Unregister a tool.

        Returns:
            True if the tool was found and removed, False otherwise
        """
        if name in self._tools:
            del self._tools[name]
            self._tool_modules.pop(name, None)
            for category_tools in self._categories.values():
                if name in category_tools:
                    category_tools.remove(name)
            logger.info(f"Unregistered tool: {name}")
            return True
        return False

    def reload(self, name: str) -> bool:
        """Reload a tool from its source module.

        Returns:
            True if the tool was reloaded successfully
        """
        module_path = self._tool_modules.get(name)
        if not module_path:
            logger.error(f"No module path recorded for tool: {name}")
            return False

        self.unregister(name)
        loaded = self.load_from_module(module_path)
        return name in loaded

    def __len__(self) -> int:
        return len(self._tools)

    def __contains__(self, name: str) -> bool:
        return name in self._tools


# Global registry singleton
tool_registry = ToolRegistry()
