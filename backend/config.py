"""Configuration module with factory methods for dependencies."""

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables
load_dotenv()


class Config:
    """Application configuration with dependency factories."""

    # LM Studio Configuration
    LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1")
    LM_STUDIO_API_KEY = os.getenv("LM_STUDIO_API_KEY", "lm-studio")
    CHAT_MODEL_NAME = os.getenv("CHAT_MODEL_NAME", "local-model")
    EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "local-model")

    # Vector Store Configuration
    VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "chroma")
    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_db")
    COLLECTION_NAME = os.getenv("COLLECTION_NAME", "email_embeddings")

    # Search Configuration
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "10"))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
    MAX_SNIPPET_LENGTH = int(os.getenv("MAX_SNIPPET_LENGTH", "500"))

    # Server Configuration
    BACKEND_HOST = os.getenv("BACKEND_HOST", "localhost")
    BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
    FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "5173"))

    # CORS Configuration
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:3000"
    ).split(",")

    @staticmethod
    def get_vector_store():
        """
        Factory method for vector store.

        Returns the appropriate vector store implementation based on configuration.
        Makes it easy to swap between different vector databases.
        """
        from backend.data.chroma_store import ChromaVectorStore

        if Config.VECTOR_STORE_TYPE == "chroma":
            return ChromaVectorStore(
                persist_dir=Config.CHROMA_PERSIST_DIR,
                collection_name=Config.COLLECTION_NAME
            )
        else:
            raise ValueError(f"Unknown vector store type: {Config.VECTOR_STORE_TYPE}")

    @staticmethod
    def get_llm_provider():
        """
        Factory method for LLM provider.

        Returns the appropriate LLM provider implementation based on configuration.
        Makes it easy to swap between different LLM providers.
        """
        from backend.llm.lm_studio_provider import LMStudioProvider

        return LMStudioProvider(
            base_url=Config.LM_STUDIO_BASE_URL,
            api_key=Config.LM_STUDIO_API_KEY,
            model_name=Config.CHAT_MODEL_NAME,
            embedding_dimension=768  # Default, can be made configurable
        )

    @staticmethod
    def get_email_parser(file_type: str):
        """
        Factory method for email parser.

        Args:
            file_type: Type of email file ("mbox" or "eml")

        Returns:
            Appropriate email parser implementation
        """
        if file_type.lower() == "mbox":
            from backend.ingestion.mbox_parser import MBOXParser
            return MBOXParser()
        elif file_type.lower() == "eml":
            from backend.ingestion.eml_parser import EMLParser
            return EMLParser()
        else:
            raise ValueError(f"Unknown email file type: {file_type}")
