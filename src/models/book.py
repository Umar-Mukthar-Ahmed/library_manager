"""
Book Model
Defines the Book data structure.
"""

from dataclasses import dataclass, asdict
from typing import Optional
from datetime import datetime


@dataclass
class Book:
    """
    Book data model.

    Attributes:
        id: Unique book identifier
        title: Book title
        author: Book author
        genre: Book genre
        year: Publication year
        isbn: ISBN number
        rating: User rating (0-5)
        status: Reading status (unread/reading/read)
        added_date: Date added to library
        notes: User notes
    """

    id: int
    title: str
    author: str
    genre: str = "Unknown"
    year: Optional[int] = None
    isbn: Optional[str] = None
    rating: Optional[float] = None
    status: str = "unread"
    added_date: str = None
    notes: str = ""

    def __post_init__(self):
        """Set default added_date if not provided."""
        if self.added_date is None:
            self.added_date = datetime.now().strftime("%Y-%m-%d")

    def to_dict(self) -> dict:
        """
        Convert book to dictionary.

        Returns:
            dict: Book as dictionary
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        """
        Create Book from dictionary.

        Args:
            data: Dictionary containing book data

        Returns:
            Book: Book instance
        """
        return cls(**data)