
"""
Utility module for Cold Mailer Pro.

Provides centralized configuration management and logging setup.
"""

from .config import settings
from .logger import setup_logger

__all__ = [
    "settings",
    "setup_logger",
]