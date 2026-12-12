
import os

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


class TavilyService:
    """Handles live web searches through Tavily."""

    def __init__(self):
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError("TAVILY_API_KEY is missing.")

        self.client = TavilyClient(api_key=api_key)

    def search(self, query: str, max_results: int = 3) -> list:
        """Search the web and return the search results."""

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not 1 <= max_results <= 20:
            raise ValueError("max_results must be between 1 and 20.")

        response = self.client.search(
            query=query,
            max_results=max_results,
        )

        return response.get("results", [])

