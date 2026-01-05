"""Abstract interface for email parser implementations."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime


class EmailData:
    """Data class representing a parsed email."""

    def __init__(
        self,
        email_id: str,
        subject: str,
        sender: str,
        recipients: List[str],
        cc: List[str],
        date: datetime,
        body: str,
        attachments: List[Dict[str, str]],
        raw_headers: Dict[str, str]
    ):
        self.email_id = email_id
        self.subject = subject
        self.sender = sender
        self.recipients = recipients
        self.cc = cc
        self.date = date
        self.body = body
        self.attachments = attachments  # [{"name": "file.pdf", "type": "application/pdf"}]
        self.raw_headers = raw_headers

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "email_id": self.email_id,
            "subject": self.subject,
            "sender": self.sender,
            "recipients": self.recipients,
            "cc": self.cc,
            "date": self.date.isoformat() if self.date else None,
            "body": self.body,
            "attachments": self.attachments,
            "has_attachments": len(self.attachments) > 0,
            "raw_headers": self.raw_headers
        }


class EmailParserInterface(ABC):
    """
    Abstract base class for email parser implementations.

    This allows parsing different email formats (MBOX, EML, PST, etc.)
    with a consistent interface.
    """

    @abstractmethod
    def parse_file(self, file_path: str) -> List[EmailData]:
        """
        Parse an email file and extract email data.

        Args:
            file_path: Path to the email file

        Returns:
            List of EmailData objects

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        pass

    @abstractmethod
    def parse_directory(self, directory_path: str) -> List[EmailData]:
        """
        Parse all email files in a directory.

        Args:
            directory_path: Path to directory containing email files

        Returns:
            List of EmailData objects from all files

        Raises:
            FileNotFoundError: If directory doesn't exist
        """
        pass
