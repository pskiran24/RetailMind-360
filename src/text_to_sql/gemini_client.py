
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Locate project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from project root
load_dotenv(PROJECT_ROOT / ".env")


class GeminiClient:
    """
    Centralized Gemini API client for RetailMind Text-to-SQL.
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from the project .env file."
            )

        self.client = genai.Client(api_key=self.api_key)

    def generate_response(self, prompt: str) -> str:
        """
        Send a prompt to Gemini and return its text response.
        """

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    def close(self):
        """Close the Gemini client."""
        self.client.close()


if __name__ == "__main__":

    gemini = GeminiClient()

    try:
        prompt = """
        You are the AI assistant for RetailMind.

        Explain in two sentences what a Text-to-SQL analytics assistant does.
        """

        answer = gemini.generate_response(prompt)

        print("\nGemini Response:")
        print(answer)

    finally:
        gemini.close()
