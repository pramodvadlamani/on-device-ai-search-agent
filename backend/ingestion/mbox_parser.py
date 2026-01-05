"""MBOX email parser implementation."""

import mailbox
import email
from email.utils import parsedate_to_datetime, parseaddr
from typing import List
import logging
import hashlib
from pathlib import Path
import os

from .email_parser_interface import EmailParserInterface, EmailData

logger = logging.getLogger(__name__)


class MBOXParser(EmailParserInterface):
    """
    Parser for MBOX format email files.

    MBOX is a common format used by Gmail exports and many email clients.
    """

    def parse_file(self, file_path: str) -> List[EmailData]:
        """Parse an MBOX file and extract all emails."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"MBOX file not found: {file_path}")

        emails = []

        try:
            mbox = mailbox.mbox(file_path)
            logger.info(f"Parsing MBOX file: {file_path}")

            for idx, message in enumerate(mbox):
                try:
                    email_data = self._parse_message(message, file_path, idx)
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.warning(f"Error parsing email {idx} in {file_path}: {e}")
                    continue

            logger.info(f"Parsed {len(emails)} emails from {file_path}")
            return emails

        except Exception as e:
            logger.error(f"Error reading MBOX file {file_path}: {e}")
            raise ValueError(f"Invalid MBOX file: {e}")

    def parse_directory(self, directory_path: str) -> List[EmailData]:
        """Parse all MBOX files in a directory."""
        if not os.path.exists(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")

        all_emails = []
        mbox_files = list(Path(directory_path).glob("**/*.mbox"))

        logger.info(f"Found {len(mbox_files)} MBOX files in {directory_path}")

        for mbox_file in mbox_files:
            try:
                emails = self.parse_file(str(mbox_file))
                all_emails.extend(emails)
            except Exception as e:
                logger.warning(f"Error parsing {mbox_file}: {e}")
                continue

        logger.info(f"Parsed total of {len(all_emails)} emails from directory")
        return all_emails

    def _parse_message(
        self,
        message: email.message.Message,
        file_path: str,
        index: int
    ) -> EmailData:
        """Parse a single email message."""

        # Generate unique email ID
        email_id = self._generate_email_id(message, file_path, index)

        # Extract subject
        subject = self._decode_header(message.get("Subject", ""))

        # Extract sender
        sender = self._extract_email_address(message.get("From", ""))

        # Extract recipients
        to_field = message.get("To", "")
        recipients = self._extract_email_addresses(to_field)

        # Extract CC
        cc_field = message.get("Cc", "")
        cc = self._extract_email_addresses(cc_field)

        # Extract date
        date = None
        try:
            date_str = message.get("Date")
            if date_str:
                date = parsedate_to_datetime(date_str)
        except Exception as e:
            logger.warning(f"Error parsing date: {e}")

        # Extract body
        body = self._extract_body(message)

        # Extract attachments
        attachments = self._extract_attachments(message)

        # Extract raw headers
        raw_headers = dict(message.items())

        return EmailData(
            email_id=email_id,
            subject=subject,
            sender=sender,
            recipients=recipients,
            cc=cc,
            date=date,
            body=body,
            attachments=attachments,
            raw_headers=raw_headers
        )

    def _generate_email_id(
        self,
        message: email.message.Message,
        file_path: str,
        index: int
    ) -> str:
        """Generate a unique ID for the email."""
        # Try to use Message-ID header
        message_id = message.get("Message-ID")
        if message_id:
            # Clean up the message ID
            return hashlib.md5(message_id.encode()).hexdigest()

        # Fallback: hash of file path + index + subject + date
        fallback_str = f"{file_path}:{index}:{message.get('Subject')}:{message.get('Date')}"
        return hashlib.md5(fallback_str.encode()).hexdigest()

    def _decode_header(self, header_value: str) -> str:
        """Decode email header that might be encoded."""
        if not header_value:
            return ""

        try:
            decoded_parts = email.header.decode_header(header_value)
            decoded_str = ""
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    decoded_str += part.decode(encoding or "utf-8", errors="ignore")
                else:
                    decoded_str += part
            return decoded_str.strip()
        except Exception as e:
            logger.warning(f"Error decoding header: {e}")
            return str(header_value)

    def _extract_email_address(self, address_str: str) -> str:
        """Extract email address from 'Name <email>' format."""
        if not address_str:
            return ""

        try:
            name, email_addr = parseaddr(address_str)
            return email_addr.strip() if email_addr else ""
        except Exception:
            return address_str.strip()

    def _extract_email_addresses(self, addresses_str: str) -> List[str]:
        """Extract multiple email addresses from comma-separated string."""
        if not addresses_str:
            return []

        addresses = []
        for addr in addresses_str.split(","):
            email_addr = self._extract_email_address(addr.strip())
            if email_addr:
                addresses.append(email_addr)

        return addresses

    def _extract_body(self, message: email.message.Message) -> str:
        """Extract email body (plain text preferred)."""
        body = ""

        if message.is_multipart():
            # Try to get plain text first
            for part in message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))

                # Skip attachments
                if "attachment" in content_disposition:
                    continue

                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                        break  # Prefer plain text
                    except Exception as e:
                        logger.warning(f"Error decoding text/plain: {e}")

            # Fallback to HTML if no plain text found
            if not body:
                for part in message.walk():
                    if part.get_content_type() == "text/html":
                        try:
                            body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                            # TODO: Could add HTML to text conversion here
                            break
                        except Exception as e:
                            logger.warning(f"Error decoding text/html: {e}")
        else:
            # Not multipart - get payload directly
            try:
                payload = message.get_payload(decode=True)
                if payload:
                    body = payload.decode("utf-8", errors="ignore")
            except Exception as e:
                logger.warning(f"Error decoding payload: {e}")
                body = str(message.get_payload())

        return body.strip()

    def _extract_attachments(self, message: email.message.Message) -> List[dict]:
        """Extract attachment information."""
        attachments = []

        if message.is_multipart():
            for part in message.walk():
                content_disposition = str(part.get("Content-Disposition", ""))

                if "attachment" in content_disposition:
                    filename = part.get_filename()
                    if filename:
                        # Decode filename if needed
                        filename = self._decode_header(filename)

                        attachments.append({
                            "name": filename,
                            "type": part.get_content_type()
                        })

        return attachments
