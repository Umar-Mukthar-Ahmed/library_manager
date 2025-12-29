"""
Display Utility
Handles UI formatting (Single Responsibility Principle).
"""

from typing import List
from src.models.book import Book


def display_books_table(books: List[Book]) -> None:
    """
    Display books in table format.

    Args:
        books: List of books to display
    """
    if not books:
        print("\n📚 No books found.")
        return

    print(f"\n{'=' * 100}")
    print(
        f"{'ID':<5} {'Title':<30} {'Author':<20} "
        f"{'Genre':<15} {'Status':<10} {'Rating':<8}"
    )
    print(f"{'=' * 100}")

    for book in books:
        rating = f"{book.rating}⭐" if book.rating else "-"
        print(
            f"{book.id:<5} {book.title[:28]:<30} "
            f"{book.author[:18]:<20} {book.genre[:13]:<15} "
            f"{book.status:<10} {rating:<8}"
        )

    print(f"{'=' * 100}")
    print(f"Total: {len(books)} book(s)\n")


def display_menu() -> None:
    """Display main menu."""
    print("\n" + "=" * 60)
    print("MENU:")
    print("1.  Add Book (Manual)")
    print("2.  Add Book (From ISBN)")
    print("3.  List All Books")
    print("4.  Search Books")
    print("5.  Update Reading Status")
    print("6.  Rate a Book")
    print("7.  Get Recommendations")
    print("8.  Organize by Genre")
    print("9.  Organize by Author")
    print("10. View Statistics")
    print("11. Delete Book")
    print("0.  Exit")
    print("=" * 60)


def display_statistics(stats: dict) -> None:
    """
    Display library statistics.

    Args:
        stats: Statistics dictionary
    """
    print(f"\n📊 Library Statistics:")
    print(f"   Total Books: {stats['total_books']}")
    print(
        f"   Read: {stats['read']} | "
        f"Reading: {stats['reading']} | "
        f"Unread: {stats['unread']}"
    )
    print(f"   Average Rating: {stats['average_rating']}⭐")
    print(
        f"   Genres: {stats['unique_genres']} | "
        f"Authors: {stats['unique_authors']}"
    )