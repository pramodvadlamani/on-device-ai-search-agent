"""Chroma vector store implementation."""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import logging

from .vector_store_interface import VectorStoreInterface

logger = logging.getLogger(__name__)


class ChromaVectorStore(VectorStoreInterface):
    """
    ChromaDB implementation of the vector store interface.

    Chroma is a lightweight, local vector database that's perfect
    for semantic search applications.
    """

    def __init__(
        self,
        persist_dir: str,
        collection_name: str = "email_embeddings"
    ):
        """
        Initialize Chroma vector store.

        Args:
            persist_dir: Directory for persistent storage
            collection_name: Name of the collection
        """
        self.persist_dir = persist_dir
        self.collection_name = collection_name

        # Initialize Chroma client with persistence
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Email embeddings for semantic search"}
        )

        logger.info(
            f"Initialized Chroma store at {persist_dir} "
            f"with collection '{collection_name}'"
        )

    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> None:
        """Add documents to Chroma collection."""
        try:
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(documents)} documents to Chroma")
        except Exception as e:
            logger.error(f"Error adding documents to Chroma: {e}")
            raise

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar documents in Chroma."""
        try:
            # Build where clause for filtering
            where_clause = None
            if filter_dict:
                where_clause = self._build_where_clause(filter_dict)

            # Perform search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause,
                include=["documents", "metadatas", "distances"]
            )

            # Format results
            formatted_results = []
            if results["ids"] and len(results["ids"][0]) > 0:
                for i in range(len(results["ids"][0])):
                    formatted_results.append({
                        "id": results["ids"][0][i],
                        "document": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "score": 1 - results["distances"][0][i],  # Convert distance to similarity
                        "distance": results["distances"][0][i]
                    })

            logger.info(f"Search returned {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            logger.error(f"Error searching Chroma: {e}")
            raise

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific document by ID."""
        try:
            result = self.collection.get(
                ids=[doc_id],
                include=["documents", "metadatas"]
            )

            if result["ids"] and len(result["ids"]) > 0:
                return {
                    "id": result["ids"][0],
                    "document": result["documents"][0],
                    "metadata": result["metadatas"][0]
                }
            return None

        except Exception as e:
            logger.error(f"Error getting document {doc_id}: {e}")
            return None

    def delete_documents(self, doc_ids: List[str]) -> None:
        """Delete documents from Chroma."""
        try:
            self.collection.delete(ids=doc_ids)
            logger.info(f"Deleted {len(doc_ids)} documents from Chroma")
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            raise

    def count_documents(self) -> int:
        """Get total document count."""
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Error counting documents: {e}")
            return 0

    def clear(self) -> None:
        """Clear all documents from the collection."""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Email embeddings for semantic search"}
            )
            logger.info(f"Cleared collection '{self.collection_name}'")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise

    def _build_where_clause(self, filter_dict: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build Chroma where clause from filter dictionary.

        Supports:
        - Exact match: {"sender": "john@example.com"}
        - Date range: {"date_from": "2024-01-01", "date_to": "2024-12-31"}
        - Has attachments: {"has_attachments": True}
        """
        where_conditions = []

        # Handle sender filter
        if "sender" in filter_dict and filter_dict["sender"]:
            where_conditions.append({"sender": {"$eq": filter_dict["sender"]}})

        # Handle recipient filter
        if "recipient" in filter_dict and filter_dict["recipient"]:
            # Note: This checks if recipient is in the recipients list
            where_conditions.append({"recipients": {"$contains": filter_dict["recipient"]}})

        # Handle has_attachments filter
        if "has_attachments" in filter_dict:
            where_conditions.append({"has_attachments": {"$eq": filter_dict["has_attachments"]}})

        # Handle date range (requires dates to be stored as ISO strings)
        if "date_from" in filter_dict and filter_dict["date_from"]:
            where_conditions.append({"date": {"$gte": filter_dict["date_from"]}})

        if "date_to" in filter_dict and filter_dict["date_to"]:
            where_conditions.append({"date": {"$lte": filter_dict["date_to"]}})

        # Combine conditions with AND
        if len(where_conditions) == 0:
            return None
        elif len(where_conditions) == 1:
            return where_conditions[0]
        else:
            return {"$and": where_conditions}
