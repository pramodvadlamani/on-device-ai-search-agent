"""LM Studio LLM provider implementation."""

from openai import OpenAI
from typing import List, Dict, Optional
import logging

from .llm_interface import LLMInterface

logger = logging.getLogger(__name__)


class LMStudioProvider(LLMInterface):
    """
    LM Studio implementation of the LLM interface.

    LM Studio provides an OpenAI-compatible API for running local models.
    This implementation uses the OpenAI Python client to communicate with
    the LM Studio server.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:1234/v1",
        api_key: str = "lm-studio",
        model_name: str = "local-model",
        embedding_dimension: int = 768
    ):
        """
        Initialize LM Studio provider.

        Args:
            base_url: LM Studio API base URL
            api_key: API key (default "lm-studio" for local)
            model_name: Model name (usually "local-model")
            embedding_dimension: Dimension of embedding vectors
        """
        self.base_url = base_url
        self.model_name = model_name
        self.embedding_dimension = embedding_dimension

        # Initialize OpenAI client pointing to LM Studio
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )

        logger.info(
            f"Initialized LM Studio provider at {base_url} "
            f"with model '{model_name}'"
        )

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Send chat messages to LM Studio and get response."""
        try:
            kwargs = {
                "model": self.model_name,
                "messages": messages,
                "temperature": temperature
            }

            if max_tokens:
                kwargs["max_tokens"] = max_tokens

            response = self.client.chat.completions.create(**kwargs)

            result = response.choices[0].message.content
            logger.debug(f"Chat response: {result[:100]}...")
            return result

        except Exception as e:
            logger.error(f"Error calling LM Studio chat API: {e}")
            raise RuntimeError(
                f"Failed to get chat response from LM Studio. "
                f"Make sure LM Studio is running at {self.base_url}. Error: {e}"
            )

    def embed(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            response = self.client.embeddings.create(
                model=self.model_name,
                input=text
            )

            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding for text: {text[:50]}...")
            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise RuntimeError(
                f"Failed to generate embedding from LM Studio. "
                f"Make sure LM Studio supports embeddings. Error: {e}"
            )

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts efficiently."""
        try:
            # LM Studio supports batch embeddings via the same API
            response = self.client.embeddings.create(
                model=self.model_name,
                input=texts
            )

            embeddings = [item.embedding for item in response.data]
            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings

        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            # Fallback to individual embedding generation
            logger.warning("Falling back to individual embedding generation")
            return [self.embed(text) for text in texts]

    def get_embedding_dimension(self) -> int:
        """Get the dimension of embedding vectors."""
        return self.embedding_dimension

    def test_connection(self) -> bool:
        """
        Test connection to LM Studio server.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try a simple chat completion
            response = self.chat(
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            logger.info("LM Studio connection test successful")
            return True
        except Exception as e:
            logger.error(f"LM Studio connection test failed: {e}")
            return False
