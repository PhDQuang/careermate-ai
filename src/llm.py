from google import genai

from src.config import GEMINI_API_KEY, GEMINI_MODEL


class GeminiLLM:
    """
    Simple Gemini client wrapper for text generation.
    """

    def __init__(self, api_key: str = GEMINI_API_KEY, model: str = GEMINI_MODEL):
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. Please add it to your .env file."
            )

        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate_text(self, prompt: str) -> str:
        """
        Generate text from Gemini model.

        Args:
            prompt: The full prompt string.

        Returns:
            Model response text.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text.strip()

        except Exception as e:
            raise RuntimeError(f"Gemini API call failed: {e}")


def get_llm() -> GeminiLLM:
    """
    Factory function for creating an LLM client.
    Later, we can extend this to support OpenAI.
    """
    return GeminiLLM()