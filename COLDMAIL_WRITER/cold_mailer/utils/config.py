from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, Optional
import os
import sys

# Get the absolute path to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

class Settings(BaseSettings):
    """
    Manages all application configuration settings using Pydantic.

    Settings are loaded from the '.env' file located in the 'config' directory.
    This provides type validation and a centralized place to manage all
    environment-specific variables.
    """
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), '..', 'config', '.env'),
        env_file_encoding='utf-8',
        extra='ignore'  # Ignores any extra env variables not defined in this class
    )

    # --- LLM Configuration ---
    GROQ_API_KEY: str

    # --- Email Sending Configuration ---
    SENDER_EMAIL: str
    SENDER_PASSWORD: str

    # --- Database Configuration ---
    SQLITE_DB_URL: str = f"sqlite:///{os.path.join(PROJECT_ROOT, 'data', 'portfolio.db')}"
    
    # --- Vector Store Configuration ---
    CHROMA_DB_PATH: str = os.path.join(PROJECT_ROOT, "data", "chroma")
    COLLECTION_NAME: str = "user_portfolio"

    # --- Application Configuration ---
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # Validate email format
    @property
    def is_valid_email_config(self) -> bool:
        """Check if email configuration is valid."""
        return bool(self.SENDER_EMAIL and self.SENDER_PASSWORD and "@" in self.SENDER_EMAIL)

    # Validate API key
    @property
    def is_valid_api_key(self) -> bool:
        """Check if API key is valid (not placeholder)."""
        return bool(self.GROQ_API_KEY and self.GROQ_API_KEY != "your_groq_api_key_here")

# Create a single, global settings instance to be imported throughout the app
try:
    settings = Settings()
except Exception as e:
    print(f"Error loading configuration: {e}")
    print("Please check your .env file and ensure all required variables are set.")
    sys.exit(1)

# Additional validation after loading settings
if not settings.is_valid_api_key:
    print("Warning: Invalid or placeholder GROQ_API_KEY detected.")
    print("Please update your .env file with a valid API key.")

if not settings.is_valid_email_config:
    print("Warning: Invalid email configuration detected.")
    print("Please update your .env file with valid email credentials.")