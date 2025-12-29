"""
Book Service
Contains business logic (Single Responsibility Principle).
"""

import logging
from typing import List, Optional, Dict
from src.models.book import Book
from src.repositories.book_repository import BookRepository
from src.services.api_service import APIService
from config.settings import settings


class BookService:
    """
    Service containing book business logic.
    Depends on abstractions (Dependency Inversion Principle).
    """

    def __init__(self, repository: BookRepository, api_service: APIService):
        """
        Initialize book service.

        Args:
            repository: Book repository instance
            api_service: API service instance
        """
        self.repository = repository
        self.api_service = api_service
        self.books = self.repository.load_all()
        self.logger = logging.getLogger('BookService')

    def add_book(
            self,
            title: str,
            author: str,
            genre: str = "Unknown",
            year: Optional[int] = None,
            isbn: Optional[str] = None
    ) -> Book:
        """
        Add a new book.

        Args:
            title: Book title
            author: Author name
            genre: Book genre
            year: Publication year
            isbn: ISBN number

        Returns:
            Book: Created book
        """
        book = Book(
            id=self._generate_id(),
            title=title.strip(),
            author=author.strip(),
            genre=genre.strip() or settings.DEFAULT_GENRE,
            year=year,
            isbn=isbn
        )

        self.books.append(book)
        self.repository.save_all(self.books)
        self.logger.info("Added book: %s", title)
        return book

    def add_book_from_isbn(self, isbn: str, genre: str = "Unknown") -> Optional[Book]:
        """
        Add book by fetching from API.

        Args:
            isbn: ISBN number
            genre: Book genre (API doesn't provide this)

        Returns:
            Optional[Book]: Created book or None
        """
        details = self.api_service.fetch_book_by_isbn(isbn)

        if details:
            # Extract year from publish_date
            year = None
            try:
                year = int(details["publish_date"].split()[-1])
            except (ValueError, IndexError, AttributeError):
                pass

            return self.add_book(
                title=details["title"],
                author=details["author"],
                genre=genre,
                year=year,
                isbn=isbn
            )
        return None

    def get_all_books(self, filter_status: str = "all") -> List[Book]:
        """
        Get all books with optional filtering.

        Args:
            filter_status: Filter by status (all/read/reading/unread)

        Returns:
            List[Book]: Filtered books
        """
        if filter_status == "all":
            return self.books
        return [book for book in self.books if book.status == filter_status]

    def search_books(self, query: str, search_by: str = "title") -> List[Book]:
        """
        Search books by field.

        Args:
            query: Search query
            search_by: Field to search (title/author/genre)

        Returns:
            List[Book]: Matching books
        """
        query_lower = query.lower().strip()
        results = [
            book for book in self.books
            if query_lower in str(getattr(book, search_by, "")).lower()
        ]
        self.logger.info("Search '%s' in %s: %d results", query, search_by, len(results))
        return results

    def update_status(self, book_id: int, status: str) -> bool:
        """
        Update book reading status.

        Args:
            book_id: Book ID
            status: New status

        Returns:
            bool: True if successful
        """
        book = self.repository.find_by_id(self.books, book_id)
        if book:
            book.status = status
            self.repository.save_all(self.books)
            self.logger.info("Updated book %d status to %s", book_id, status)
            return True
        return False

    def rate_book(self, book_id: int, rating: float) -> bool:
        """
        Rate a book.

        Args:
            book_id: Book ID
            rating: Rating (0-5)

        Returns:
            bool: True if successful
        """
        if not settings.MIN_RATING <= rating <= settings.MAX_RATING:
            return False

        book = self.repository.find_by_id(self.books, book_id)
        if book:
            book.rating = rating
            self.repository.save_all(self.books)
            self.logger.info("Rated book %d: %.1f stars", book_id, rating)
            return True
        return False

    def delete_book(self, book_id: int) -> bool:
        """
        Delete a book.

        Args:
            book_id: Book ID

        Returns:
            bool: True if successful
        """
        book = self.repository.find_by_id(self.books, book_id)
        if book:
            self.books.remove(book)
            self.repository.save_all(self.books)
            self.logger.info("Deleted book %d", book_id)
            return True
        return False

    def get_recommendations(
            self,
            genre: Optional[str] = None,
            min_rating: float = 4.0
    ) -> List[Book]:
        """
        Get book recommendations.

        Args:
            genre: Filter by genre
            min_rating: Minimum rating

        Returns:
            List[Book]: Recommended books
        """
        recommendations = [
            book for book in self.books
            if book.rating and book.rating >= min_rating
               and (genre is None or book.genre.lower() == genre.lower())
        ]
        recommendations.sort(key=lambda x: x.rating or 0, reverse=True)
        return recommendations

    def organize_by_genre(self) -> Dict[str, List[Book]]:
        """
        Organize books by genre.

        Returns:
            Dict[str, List[Book]]: Books grouped by genre
        """
        organized = {}
        for book in self.books:
            if book.genre not in organized:
                organized[book.genre] = []
            organized[book.genre].append(book)
        return organized

    def organize_by_author(self) -> Dict[str, List[Book]]:
        """
        Organize books by author.

        Returns:
            Dict[str, List[Book]]: Books grouped by author
        """
        organized = {}
        for book in self.books:
            if book.author not in organized:
                organized[book.author] = []
            organized[book.author].append(book)
        return organized

    def get_statistics(self) -> Dict:
        """
        Get library statistics.

        Returns:
            Dict: Statistics dictionary
        """
        total = len(self.books)
        read = sum(1 for book in self.books if book.status == "read")
        reading = sum(1 for book in self.books if book.status == "reading")
        unread = sum(1 for book in self.books if book.status == "unread")

        rated_books = [book for book in self.books if book.rating]
        avg_rating = (
            sum(book.rating for book in rated_books) / len(rated_books)
            if rated_books else 0
        )

        genres = {book.genre for book in self.books}
        authors = {book.author for book in self.books}

        return {
            "total_books": total,
            "read": read,
            "reading": reading,
            "unread": unread,
            "average_rating": round(avg_rating, 2),
            "unique_genres": len(genres),
            "unique_authors": len(authors)
        }

    def _generate_id(self) -> int:
        """
        Generate unique book ID.

        Returns:
            int: New ID
        """
        if not self.books:
            return 1
        return max(book.id for book in self.books) + 1