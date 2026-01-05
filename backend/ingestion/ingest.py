#!/usr/bin/env python3
"""
Email ingestion script - Standalone tool for loading emails into vector store.

This script can run independently of the web application.

Usage:
    python backend/ingestion/ingest.py --data-dir ./data/emails
    python backend/ingestion/ingest.py --file ./data/emails/sample.mbox
    python backend/ingestion/ingest.py --clear  # Clear existing data
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List
import os

# Add parent directory to path to import backend modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.config import Config
from backend.ingestion.email_parser_interface import EmailData
from backend.ingestion.mbox_parser import MBOXParser
from backend.ingestion.eml_parser import EMLParser

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EmailIngestion:
    """Email ingestion orchestrator."""

    def __init__(self):
        """Initialize ingestion with vector store and LLM provider."""
        logger.info("Initializing email ingestion...")

        # Get dependencies from config
        self.vector_store = Config.get_vector_store()
        self.llm_provider = Config.get_llm_provider()

        logger.info("Email ingestion initialized successfully")

    def ingest_file(self, file_path: str, file_type: str = None) -> int:
        """
        Ingest a single email file.

        Args:
            file_path: Path to email file
            file_type: File type ("mbox" or "eml"), auto-detected if None

        Returns:
            Number of emails ingested
        """
        # Auto-detect file type if not specified
        if file_type is None:
            file_type = self._detect_file_type(file_path)

        logger.info(f"Ingesting {file_type.upper()} file: {file_path}")

        # Get appropriate parser
        parser = Config.get_email_parser(file_type)

        # Parse emails
        emails = parser.parse_file(file_path)
        logger.info(f"Parsed {len(emails)} emails from {file_path}")

        # Process and store emails
        count = self._process_emails(emails)

        return count

    def ingest_directory(self, directory_path: str) -> int:
        """
        Ingest all email files from a directory.

        Args:
            directory_path: Path to directory containing email files

        Returns:
            Number of emails ingested
        """
        logger.info(f"Ingesting emails from directory: {directory_path}")

        if not os.path.exists(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")

        total_count = 0

        # Process MBOX files
        mbox_parser = MBOXParser()
        mbox_emails = mbox_parser.parse_directory(directory_path)
        if mbox_emails:
            count = self._process_emails(mbox_emails)
            total_count += count
            logger.info(f"Ingested {count} emails from MBOX files")

        # Process EML files
        eml_parser = EMLParser()
        eml_emails = eml_parser.parse_directory(directory_path)
        if eml_emails:
            count = self._process_emails(eml_emails)
            total_count += count
            logger.info(f"Ingested {count} emails from EML files")

        return total_count

    def _process_emails(self, emails: List[EmailData]) -> int:
        """
        Process and store emails in vector store.

        Args:
            emails: List of parsed EmailData objects

        Returns:
            Number of emails successfully stored
        """
        if not emails:
            logger.warning("No emails to process")
            return 0

        logger.info(f"Processing {len(emails)} emails...")

        # Prepare data for embedding
        documents = []
        metadatas = []
        ids = []

        for email_data in emails:
            # Create searchable document (subject + body)
            doc_text = f"{email_data.subject}\n\n{email_data.body}"
            documents.append(doc_text)

            # Prepare metadata
            metadata = email_data.to_dict()
            # Remove fields that aren't simple types (Chroma only accepts str, int, float, bool)
            metadata.pop("body", None)
            metadata.pop("recipients", None)
            metadata.pop("cc", None)
            metadata.pop("attachments", None)
            metadata.pop("raw_headers", None)
            metadatas.append(metadata)

            ids.append(email_data.email_id)

        # Generate embeddings in batches
        logger.info("Generating embeddings...")
        batch_size = 100
        total_stored = 0

        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i + batch_size]
            batch_metadata = metadatas[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]

            try:
                # Generate embeddings
                embeddings = self.llm_provider.embed_batch(batch_docs)

                # Store in vector database
                self.vector_store.add_documents(
                    documents=batch_docs,
                    embeddings=embeddings,
                    metadatas=batch_metadata,
                    ids=batch_ids
                )

                total_stored += len(batch_docs)
                logger.info(f"Stored {total_stored}/{len(documents)} emails...")

            except Exception as e:
                logger.error(f"Error processing batch {i}: {e}")
                continue

        logger.info(f"Successfully ingested {total_stored} emails")
        return total_stored

    def _detect_file_type(self, file_path: str) -> str:
        """Detect file type from extension."""
        ext = Path(file_path).suffix.lower()

        if ext == ".mbox":
            return "mbox"
        elif ext == ".eml":
            return "eml"
        else:
            raise ValueError(
                f"Unknown file type: {ext}. Supported types: .mbox, .eml"
            )

    def clear_all(self):
        """Clear all data from vector store."""
        logger.warning("Clearing all data from vector store...")
        self.vector_store.clear()
        logger.info("Vector store cleared")

    def get_stats(self):
        """Get statistics about stored emails."""
        count = self.vector_store.count_documents()
        logger.info(f"Total emails in vector store: {count}")
        return count


def main():
    """Main entry point for ingestion script."""
    parser = argparse.ArgumentParser(
        description="Ingest emails into vector database for search"
    )

    parser.add_argument(
        "--file",
        type=str,
        help="Path to single email file (MBOX or EML)"
    )

    parser.add_argument(
        "--data-dir",
        type=str,
        help="Path to directory containing email files"
    )

    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear all existing data before ingesting"
    )

    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show statistics about stored emails"
    )

    args = parser.parse_args()

    try:
        # Initialize ingestion
        ingestion = EmailIngestion()

        # Handle clear flag
        if args.clear:
            ingestion.clear_all()

        # Handle stats flag
        if args.stats:
            ingestion.get_stats()
            return

        # Ingest file or directory
        if args.file:
            count = ingestion.ingest_file(args.file)
            logger.info(f"✓ Successfully ingested {count} emails from file")

        elif args.data_dir:
            count = ingestion.ingest_directory(args.data_dir)
            logger.info(f"✓ Successfully ingested {count} emails from directory")

        else:
            logger.error("Please specify --file or --data-dir")
            parser.print_help()
            sys.exit(1)

        # Show final stats
        total = ingestion.get_stats()
        logger.info(f"✓ Total emails in database: {total}")

    except Exception as e:
        logger.error(f"✗ Ingestion failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
