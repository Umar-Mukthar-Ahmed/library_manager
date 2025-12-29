"""
Application Settings
Load configuration from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application configuration settings."""

    # Storage
    STORAGE_PATH = os.getenv('STORAGE_PATH', 'data/books.json')

    # Logging
    LOG_DIRECTORY = os.getenv('LOG_DIRECTORY', 'logs')
    LOG_FILE = os.getenv('LOG_FILE', 'library.log')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # API
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', '5'))
    OPEN_LIBRARY_API = os.getenv(
        'OPEN_LIBRARY_API',
        'https://openlibrary.org/api/books'
    )
    GOOGLE_BOOKS_API = os.getenv(
        'GOOGLE_BOOKS_API',
        'https://www.googleapis.com/books/v1/volumes'
    )
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')

    # Application
    APP_NAME = os.getenv('APP_NAME', 'Mini Library Manager')
    DEFAULT_GENRE = os.getenv('DEFAULT_GENRE', 'Unknown')

    # Rating
    MIN_RATING = float(os.getenv('MIN_RATING', '0.0'))
    MAX_RATING = float(os.getenv('MAX_RATING', '5.0'))

    # Book Status
    VALID_STATUSES = os.getenv('VALID_STATUSES', 'unread,reading,read').split(',')

    @classmethod
    def validate(cls):
        """Validate required settings."""
        if not cls.STORAGE_PATH:
            raise ValueError("STORAGE_PATH must be set")

        if cls.MIN_RATING >= cls.MAX_RATING:
            raise ValueError("MIN_RATING must be less than MAX_RATING")

        if not cls.VALID_STATUSES:
            raise ValueError("VALID_STATUSES must be set")


# Create settings instance
settings = Settings()

# Validate on import
settings.validate()