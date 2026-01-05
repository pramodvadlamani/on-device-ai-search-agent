"""Search service for email semantic search."""

from typing import List, Dict, Any, Optional
import logging

from backend.data.vector_store_interface import VectorStoreInterface
from backend.llm.llm_interface import LLMInterface
from backend.config import Config

logger = logging.getLogger(__name__)


class SearchService:
    """
    Service for performing semantic search on emails.

    Depends only on interfaces - no knowledge of specific implementations
    (Chroma, LM Studio, etc.)
    """

    def __init__(
        self,
        vector_store: VectorStoreInterface,
        llm_provider: LLMInterface
    ):
        """
        Initialize search service.

        Args:
            vector_store: Vector store implementation
            llm_provider: LLM provider implementation
        """
        self.vector_store = vector_store
        self.llm_provider = llm_provider

    def search(
        self,
        query: str,
        top_k: int = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search on emails.

        Args:
            query: Search query text
            top_k: Number of results to return
            filters: Optional metadata filters

        Returns:
            List of matching email results with snippets
        """
        if top_k is None:
            top_k = Config.TOP_K_RESULTS

        logger.info(f"Searching for: '{query}' (top_k={top_k})")

        try:
            # Generate query embedding
            query_embedding = self.llm_provider.embed(query)

            # Search vector store
            results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=top_k,
                filter_dict=filters
            )

            # Format results with snippets
            formatted_results = []
            for result in results:
                formatted_result = self._format_search_result(result, query)
                formatted_results.append(formatted_result)

            logger.info(f"Found {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

    def _format_search_result(
        self,
        result: Dict[str, Any],
        query: str
    ) -> Dict[str, Any]:
        """
        Format a search result with snippet extraction.

        Args:
            result: Raw result from vector store
            query: Original query for context

        Returns:
            Formatted result with snippet
        """
        metadata = result.get("metadata", {})
        document = result.get("document", "")

        # Extract snippet
        snippet = self._extract_snippet(document, Config.MAX_SNIPPET_LENGTH)

        return {
            "email_id": result.get("id"),
            "subject": metadata.get("subject", ""),
            "sender": metadata.get("sender", ""),
            "recipients": metadata.get("recipients", []),
            "date": metadata.get("date", ""),
            "snippet": snippet,
            "score": result.get("score", 0),
            "has_attachments": metadata.get("has_attachments", False),
            "attachments": metadata.get("attachments", [])
        }

    def _extract_snippet(self, text: str, max_length: int) -> str:
        """
        Extract a snippet from text.

        Args:
            text: Full text
            max_length: Maximum snippet length

        Returns:
            Snippet with ellipsis if truncated
        """
        if not text:
            return ""

        # Clean up whitespace
        text = " ".join(text.split())

        if len(text) <= max_length:
            return text

        # Truncate and add ellipsis
        snippet = text[:max_length].rsplit(" ", 1)[0]
        return snippet + "..."

    def get_email_by_id(self, email_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve full email by ID.

        Args:
            email_id: Email ID

        Returns:
            Full email data or None if not found
        """
        logger.info(f"Retrieving email: {email_id}")

        try:
            result = self.vector_store.get_document(email_id)

            if not result:
                logger.warning(f"Email not found: {email_id}")
                return None

            # Format full email
            metadata = result.get("metadata", {})
            document = result.get("document", "")

            # Extract body from document (format is "subject\n\nbody")
            parts = document.split("\n\n", 1)
            body = parts[1] if len(parts) > 1 else document

            return {
                "email_id": email_id,
                "subject": metadata.get("subject", ""),
                "sender": metadata.get("sender", ""),
                "recipients": metadata.get("recipients", []),
                "cc": metadata.get("cc", []),
                "date": metadata.get("date", ""),
                "body": body,
                "attachments": metadata.get("attachments", []),
                "raw_headers": metadata.get("raw_headers", {})
            }

        except Exception as e:
            logger.error(f"Error retrieving email {email_id}: {e}")
            return None
