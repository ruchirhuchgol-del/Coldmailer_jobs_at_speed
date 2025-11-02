"""
Database module for Cold Mailer Pro.

This module provides the necessary tools for interacting with both the
relational SQLite database (for user profiles and application tracking)
and the ChromaDB vector store (for portfolio semantic search).
"""

from .models import (
    init_db,
    get_db_session,
    UserProfile,
    Application
)
from .vector_store import PortfolioVectorStore

__all__ = [
    "init_db",
    "get_db_session",
    "UserProfile",
    "Application",
    "PortfolioVectorStore",
]