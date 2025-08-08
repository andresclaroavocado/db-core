"""
Async SQLAlchemy Core - Foundation library for async database operations.

This library provides:
- DatabaseManager for connection management
- Base declarative class with naming conventions
- Session management with async context managers
- Health check utilities
"""

from .database import DatabaseManager, Base
from .health import health_check

__version__ = "0.1.0"
__all__ = ["DatabaseManager", "Base", "health_check"]