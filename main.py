"""
Main Application Entry Point
Handles user interaction (Interface Segregation Principle).
"""

from src.services.book_service import BookService
from src.services.api_service import APIService
from src.repositories.book_repository import BookRepository
from src.utils.logger import setup_logger
from src.utils.display import display_books_table, display_menu, display_statistics
from config.settings import settings


def main() -> None:
    """Main application loop."""
    # Setup
    logger = setup_logger()
    logger.info("Application started")

    # Initialize dependencies using settings
    repository = BookRepository()  # Uses settings.STORAGE_PATH
    api_service = APIService()  # Uses settings for API config
    book_service = BookService(repository, api_service)

    print("\n" + "=" * 60)
    print(f"📚 {settings.APP_NAME}")
    print("=" * 60)

    # Display initial statistics
    display_statistics(book_service.get_statistics())

    # Main loop
    while True:
        display_menu()
        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                # Add book manually
                print("\n➕ ADD NEW BOOK")
                title = input("Title: ").strip()
                if not title:
                    print("❌ Title cannot be empty")
                    continue

                author = input("Author: ").strip()
                if not author:
                    print("❌ Author cannot be empty")
                    continue

                genre = input("Genre: ").strip() or "Unknown"
                year_input = input("Year (optional): ").strip()
                year = int(year_input) if year_input.isdigit() else None
                isbn = input("ISBN (optional): ").strip() or None

                book = book_service.add_book(title, author, genre, year, isbn)
                print(f"✅ Added: '{book.title}' by {book.author}")

            elif choice == "2":
                # Add book from ISBN
                print("\n🔍 ADD BOOK FROM ISBN")
                isbn = input("Enter ISBN: ").strip()
                if not isbn:
                    print("❌ ISBN cannot be empty")
                    continue

                genre = input("Genre (API doesn't provide this): ").strip() or "Unknown"
                print(f"🔍 Fetching details for ISBN: {isbn}...")

                book = book_service.add_book_from_isbn(isbn, genre)
                if book:
                    print(f"✅ Added: '{book.title}' by {book.author}")
                else:
                    print(f"❌ Could not fetch details for ISBN: {isbn}")

            elif choice == "3":
                # List books
                print("\n📚 ALL BOOKS")
                filter_choice = input(
                    "Filter by (all/read/reading/unread) [all]: "
                ).strip() or "all"
                books = book_service.get_all_books(filter_choice)
                display_books_table(books)

            elif choice == "4":
                # Search books
                print("\n🔍 SEARCH BOOKS")
                search_by = input(
                    "Search by (title/author/genre) [title]: "
                ).strip() or "title"
                query = input(f"Enter {search_by}: ").strip()

                if query:
                    results = book_service.search_books(query, search_by)
                    display_books_table(results)
                else:
                    print("❌ Search query cannot be empty")

            elif choice == "5":
                # Update status
                print("\n📖 UPDATE READING STATUS")
                try:
                    book_id = int(input("Enter Book ID: ").strip())
                    status = input("Status (unread/reading/read): ").strip()

                    if status in ['unread', 'reading', 'read']:
                        if book_service.update_status(book_id, status):
                            print(f"✅ Status updated to: {status}")
                        else:
                            print(f"❌ Book ID {book_id} not found")
                    else:
                        print("❌ Invalid status")
                except ValueError:
                    print("❌ Invalid Book ID")

            elif choice == "6":
                # Rate book
                print("\n⭐ RATE A BOOK")
                try:
                    book_id = int(input("Enter Book ID: ").strip())
                    rating = float(input("Rating (0-5): ").strip())

                    if book_service.rate_book(book_id, rating):
                        print(f"✅ Rated: {rating}⭐")
                    else:
                        print("❌ Rating failed (invalid ID or rating)")
                except ValueError:
                    print("❌ Invalid input")

            elif choice == "7":
                # Recommendations
                print("\n💡 RECOMMENDATIONS")
                genre = input("Genre (optional): ").strip() or None
                min_rating_input = input("Minimum rating [4.0]: ").strip()

                try:
                    min_rating = float(min_rating_input) if min_rating_input else 4.0
                    recommendations = book_service.get_recommendations(genre, min_rating)
                    display_books_table(recommendations)
                except ValueError:
                    print("❌ Invalid rating value")

            elif choice == "8":
                # Organize by genre
                print("\n🏷️  BOOKS BY GENRE")
                organized = book_service.organize_by_genre()
                for genre, books in organized.items():
                    print(f"\n📚 {genre} ({len(books)} books)")
                    display_books_table(books)

            elif choice == "9":
                # Organize by author
                print("\n✍️  BOOKS BY AUTHOR")
                organized = book_service.organize_by_author()
                for author, books in organized.items():
                    print(f"\n📚 {author} ({len(books)} books)")
                    display_books_table(books)

            elif choice == "10":
                # Statistics
                print("\n📊 LIBRARY STATISTICS")
                stats = book_service.get_statistics()
                print(f"\n{'='*60}")
                print(f"Total Books: {stats['total_books']}")
                print(f"Read: {stats['read']}")
                print(f"Currently Reading: {stats['reading']}")
                print(f"Unread: {stats['unread']}")
                print(f"Average Rating: {stats['average_rating']}⭐")
                print(f"Unique Genres: {stats['unique_genres']}")
                print(f"Unique Authors: {stats['unique_authors']}")
                print(f"{'='*60}")

            elif choice == "11":
                # Delete book
                print("\n🗑️  DELETE BOOK")
                try:
                    book_id = int(input("Enter Book ID: ").strip())
                    if book_service.delete_book(book_id):
                        print("✅ Book deleted")
                    else:
                        print(f"❌ Book ID {book_id} not found")
                except ValueError:
                    print("❌ Invalid Book ID")

            elif choice == "0":
                print("\n👋 Thank you for using Mini Library Manager!")
                print("📚 Your library has been saved.\n")
                logger.info("Application closed by user")
                break

            else:
                print("\n❌ Invalid choice. Please try again.")

        except Exception as error:
            logger.error("Error in main loop: %s", error)
            print(f"\n❌ An error occurred: {error}")


if __name__ == "__main__":
    main()