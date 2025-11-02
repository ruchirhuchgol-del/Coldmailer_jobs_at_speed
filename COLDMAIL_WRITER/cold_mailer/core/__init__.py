
"""
Core business logic for the Cold Mailer Pro application.

This module contains the primary logic for interacting with the LLM
and for sending emails.
"""

from .llm_handler import LLMHandler
from .email_sender import EmailSender

__all__ = [
    "LLMHandler",
    "EmailSender",
]