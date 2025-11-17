"""
SQLite AI Agent Package
An intelligent agent that can interact with SQLite databases using Ollama.
"""

from .agent import SQLiteAgent
from .sqlite_tool import SQLiteTool

__version__ = "1.0.0"
__all__ = ["SQLiteAgent", "SQLiteTool"]
