"""Abstract interface for vector store implementations."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class VectorStoreInterface(ABC):
    """
    Abstract base class for vector store implementations.

    This allows easy switching between different vector databases
    (Chroma, Pinecone, Weaviate, FAISS, etc.) without changing
    the service layer code.
    """

    @abstractmethod
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> None:
        """
        Add documents to the vector store.

        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: List of unique document IDs
        """
        pass

    @abstractmethod
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents using vector similarity.

        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_dict: Optional metadata filters

        Returns:
            List of matching documents with metadata and scores
        """
        pass

    @abstractmethod
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific document by ID.

        Args:
            doc_id: Document ID

        Returns:
            Document data with metadata, or None if not found
        """
        pass

    @abstractmethod
    def delete_documents(self, doc_ids: List[str]) -> None:
        """
        Delete documents from the vector store.

        Args:
            doc_ids: List of document IDs to delete
        """
        pass

    @abstractmethod
    def count_documents(self) -> int:
        """
        Get the total number of documents in the store.

        Returns:
            Total document count
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all documents from the vector store."""
        pass
