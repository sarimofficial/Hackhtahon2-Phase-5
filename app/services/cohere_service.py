"""Cohere API service wrapper for AI chatbot."""

import asyncio
from typing import List, Dict, Any, Optional
import cohere
from cohere import AsyncClient
from ..config import settings


class CohereService:
    """Wrapper for Cohere API with retry logic."""

    def __init__(self):
        """Initialize Cohere client."""
        api_key = settings.COHERE_API_KEY
        if not api_key:
            raise ValueError("COHERE_API_KEY environment variable not set")

        self.client = AsyncClient(api_key=api_key)
        self.model = "command-r-plus-08-2024"  # Updated from deprecated command-r-plus

    async def chat(
        self,
        message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        max_retries: int = 1
    ) -> Any:
        """
        Send a chat message to Cohere API with retry logic.

        Args:
            message: User message
            chat_history: Previous conversation messages
            tools: Tool definitions for function calling
            max_retries: Number of retries on failure (default: 1)

        Returns:
            Cohere chat response

        Raises:
            Exception: If all retries fail
        """
        for attempt in range(max_retries + 1):
            try:
                response = await self.client.chat(
                    model=self.model,
                    message=message,
                    chat_history=chat_history or [],
                    tools=tools or [],
                )
                return response
            except Exception as e:
                if attempt < max_retries:
                    # Exponential backoff: wait 1 second before retry
                    await asyncio.sleep(1)
                    continue
                else:
                    # All retries exhausted - include actual error for debugging
                    error_msg = f"I'm having trouble connecting. Please try again. (Error: {str(e)})"
                    raise Exception(error_msg)

    async def close(self):
        """Close the Cohere client."""
        await self.client.close()


# Global instance
_cohere_service: Optional[CohereService] = None


def get_cohere_service() -> CohereService:
    """Get or create the global Cohere service instance."""
    global _cohere_service
    if _cohere_service is None:
        _cohere_service = CohereService()
    return _cohere_service
