"""
Book Repository
Handles data persistence (Single Responsibility Principle).
"""

import json
import logging
from pathlib import Path
from typing import List, Optional
from src.models.book import Book
from config.settings import settings


class BookRepository:
    """
    Repository for book data persistence.
    Uses storage path from settings.
    """

    def __init__(self, storage_path: str = None):
        """
        Initialize repository.

        Args:
            storage_path: Optional override for storage path
        """
        self.storage_path = Path(storage_path or settings.STORAGE_PATH)
        self.logger = logging.getLogger('BookRepository')

    def load_all(self) -> List[Book]:
        """
        Load all books from storage.

        Returns:
            List[Book]: List of all books
        """
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    books = [Book.from_dict(book_data) for book_data in data]
                    self.logger.info("Loaded %d books", len(books))
                    return books
            self.logger.info("No storage file found, returning empty list")
            return []
        except json.JSONDecodeError as error:
            self.logger.error("JSON decode error: %s", error)
            return []
        except Exception as error:
            self.logger.error("Error loading books: %s", error)
            return []

    def save_all(self, books: List[Book]) -> bool:
        """
        Save all books to storage.

        Args:
            books: List of books to save

        Returns:
            bool: True if successful
        """
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            data = [book.to_dict() for book in books]
            with open(self.storage_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
            self.logger.info("Saved %d books", len(books))
            return True
        except Exception as error:
            self.logger.error("Error saving books: %s", error)
            return False

    def find_by_id(self, books: List[Book], book_id: int) -> Optional[Book]:
        """Find book by ID."""
        for book in books:
            if book.id == book_id:
                return book
        return None