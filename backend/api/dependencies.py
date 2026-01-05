"""Dependency injection for API routes."""

from functools import lru_cache

from backend.config import Config
from backend.services.search_service import SearchService
from backend.services.chat_service import ChatService


@lru_cache()
def get_vector_store():
    """Get vector store instance (cached)."""
    return Config.get_vector_store()


@lru_cache()
def get_llm_provider():
    """Get LLM provider instance (cached)."""
    return Config.get_llm_provider()


def get_search_service():
    """Get search service instance."""
    vector_store = get_vector_store()
    llm_provider = get_llm_provider()
    return SearchService(vector_store, llm_provider)


def get_chat_service():
    """Get chat service instance."""
    vector_store = get_vector_store()
    llm_provider = get_llm_provider()
    return ChatService(vector_store, llm_provider)
