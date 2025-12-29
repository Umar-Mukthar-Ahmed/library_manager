"""
API Service
Handles external API calls (Single Responsibility Principle).
"""

import logging
from typing import Optional, Dict
import requests
from config.settings import settings


class APIService:
    """
    Service for external book API calls.
    Uses configuration from settings.
    """

    def __init__(self):
        """Initialize API service with settings."""
        self.logger = logging.getLogger('APIService')
        self.timeout = settings.API_TIMEOUT
        self.open_library_url = settings.OPEN_LIBRARY_API
        self.google_books_url = settings.GOOGLE_BOOKS_API
        self.google_api_key = settings.GOOGLE_API_KEY

    def fetch_book_by_isbn(self, isbn: str) -> Optional[Dict]:
        """
        Fetch book details from Open Library API.

        Args:
            isbn: ISBN number

        Returns:
            Optional[Dict]: Book details or None
        """
        try:
            url = f"{self.open_library_url}?bibkeys=ISBN:{isbn}&format=json&jscmd=data"
            self.logger.info("Fetching ISBN: %s", isbn)

            response = requests.get(url, timeout=self.timeout)

            if response.status_code == 200:
                data = response.json()
                key = f"ISBN:{isbn}"

                if key in data:
                    self.logger.info("Successfully fetched ISBN: %s", isbn)
                    return self._parse_open_library_response(data[key])

            self.logger.warning("No data found for ISBN: %s", isbn)
            return None

        except requests.exceptions.Timeout:
            self.logger.error("API timeout for ISBN: %s", isbn)
            return None
        except Exception as error:
            self.logger.error("API error: %s", error)
            return None

    def fetch_from_google_books(self, isbn: str) -> Optional[Dict]:
        """
        Fetch book details from Google Books API.

        Args:
            isbn: ISBN number

        Returns:
            Optional[Dict]: Book details or None
        """
        try:
            params = {"q": f"isbn:{isbn}"}
            if self.google_api_key:
                params["key"] = self.google_api_key

            response = requests.get(
                self.google_books_url,
                params=params,
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()

                if data.get("totalItems", 0) > 0:
                    book_data = data["items"][0]["volumeInfo"]
                    self.logger.info("Fetched from Google Books: ISBN %s", isbn)
                    return self._parse_google_books_response(book_data)

            self.logger.warning("No data from Google Books for ISBN: %s", isbn)
            return None

        except requests.exceptions.Timeout:
            self.logger.error("Google Books API timeout for ISBN: %s", isbn)
            return None
        except Exception as error:
            self.logger.error("Google Books API error: %s", error)
            return None

    @staticmethod
    def _parse_open_library_response(data: Dict) -> Dict:
        """Parse Open Library API response."""
        return {
            "title": data.get("title", "Unknown"),
            "author": data.get("authors", [{}])[0].get("name", "Unknown"),
            "year": None,
            "publish_date": data.get("publish_date", "Unknown"),
            "publishers": [p.get("name") for p in data.get("publishers", [])],
            "pages": data.get("number_of_pages", "Unknown")
        }

    @staticmethod
    def _parse_google_books_response(data: Dict) -> Dict:
        """Parse Google Books API response."""
        authors = data.get("authors", ["Unknown"])
        return {
            "title": data.get("title", "Unknown"),
            "author": authors[0] if authors else "Unknown",
            "year": None,
            "publish_date": data.get("publishedDate", "Unknown"),
            "publishers": [data.get("publisher", "Unknown")],
            "pages": data.get("pageCount", "Unknown")
        }