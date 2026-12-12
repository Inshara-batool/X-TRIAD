
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()


class GeminiService:
    """Handles communication between X-TRIAD and Gemini."""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_MODEL")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        if not self.model:
            raise ValueError("GEMINI_MODEL is missing.")

        self.client = genai.Client(api_key=api_key)

    def generate_response(self, prompt: str) -> str:
        """Send a prompt to Gemini and return its text response."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            return response.text

        except errors.APIError as exc:
            raise RuntimeError(
                f"Gemini API error ({exc.code}): {exc.message}"
            ) from exc

