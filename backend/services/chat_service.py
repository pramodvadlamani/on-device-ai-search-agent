"""Chat service for conversational email queries."""

from typing import List, Dict, Any, Optional
import logging

from backend.data.vector_store_interface import VectorStoreInterface
from backend.llm.llm_interface import LLMInterface
from backend.config import Config

logger = logging.getLogger(__name__)


class ChatService:
    """
    Service for conversational email queries using RAG (Retrieval Augmented Generation).

    Combines semantic search with LLM to answer questions about emails.
    """

    def __init__(
        self,
        vector_store: VectorStoreInterface,
        llm_provider: LLMInterface
    ):
        """
        Initialize chat service.

        Args:
            vector_store: Vector store implementation
            llm_provider: LLM provider implementation
        """
        self.vector_store = vector_store
        self.llm_provider = llm_provider

    def chat(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = None
    ) -> Dict[str, Any]:
        """
        Process a chat message with email context.

        Args:
            message: User message/question
            conversation_history: Previous messages in conversation
            filters: Optional email filters
            top_k: Number of emails to retrieve for context

        Returns:
            Dict with response and source emails
        """
        if top_k is None:
            top_k = Config.TOP_K_RESULTS

        logger.info(f"Processing chat message: '{message[:100]}...'")

        try:
            # 1. Perform semantic search to find relevant emails
            query_embedding = self.llm_provider.embed(message)

            relevant_emails = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=top_k,
                filter_dict=filters
            )

            logger.info(f"Found {len(relevant_emails)} relevant emails")

            # 2. Build context from relevant emails
            context = self._build_context(relevant_emails)

            # 3. Create messages for LLM
            messages = self._build_messages(
                user_message=message,
                context=context,
                conversation_history=conversation_history
            )

            # 4. Get LLM response
            response = self.llm_provider.chat(
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )

            logger.info(f"Generated response: {response[:100]}...")

            # 5. Format sources
            sources = self._format_sources(relevant_emails)

            return {
                "response": response,
                "sources": sources,
                "num_sources": len(sources)
            }

        except Exception as e:
            logger.error(f"Chat failed: {e}")
            raise

    def _build_context(self, emails: List[Dict[str, Any]]) -> str:
        """
        Build context string from retrieved emails.

        Args:
            emails: List of relevant email results

        Returns:
            Formatted context string
        """
        if not emails:
            return "No relevant emails found."

        context_parts = []

        for idx, email in enumerate(emails, 1):
            metadata = email.get("metadata", {})
            document = email.get("document", "")

            # Format email for context
            email_context = f"""
Email {idx}:
Subject: {metadata.get('subject', 'N/A')}
From: {metadata.get('sender', 'N/A')}
Date: {metadata.get('date', 'N/A')}
Content: {document[:500]}...
"""
            context_parts.append(email_context.strip())

        return "\n\n".join(context_parts)

    def _build_messages(
        self,
        user_message: str,
        context: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """
        Build message list for LLM including system prompt and context.

        Args:
            user_message: Current user message
            context: Email context
            conversation_history: Previous conversation

        Returns:
            List of messages for LLM
        """
        messages = []

        # System instructions (prepended to user message since LM Studio doesn't support system role)
        system_instructions = """You are an intelligent email assistant. You help users find and understand information from their emails.

Guidelines:
- Answer based on the email content provided
- Be concise and helpful
- If the emails don't contain enough information to answer, say so
- Reference specific emails when relevant
- For questions about implications or analysis, use your knowledge combined with email context

"""

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)

        # Add current query with context (including system instructions)
        user_prompt = f"""{system_instructions}Relevant emails:

{context}

---

User question: {user_message}

Please answer based on the emails provided above."""

        messages.append({"role": "user", "content": user_prompt})

        return messages

    def _format_sources(self, emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format email results as sources.

        Args:
            emails: List of email results

        Returns:
            Formatted source list
        """
        sources = []

        for email in emails:
            metadata = email.get("metadata", {})
            document = email.get("document", "")

            # Extract snippet
            snippet = document[:Config.MAX_SNIPPET_LENGTH]
            if len(document) > Config.MAX_SNIPPET_LENGTH:
                snippet = snippet.rsplit(" ", 1)[0] + "..."

            sources.append({
                "email_id": email.get("id"),
                "subject": metadata.get("subject", ""),
                "sender": metadata.get("sender", ""),
                "date": metadata.get("date", ""),
                "snippet": snippet,
                "score": email.get("score", 0)
            })

        return sources
