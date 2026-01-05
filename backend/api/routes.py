"""API route definitions."""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging

from backend.api.models import (
    SearchRequest, SearchResponse, EmailSnippet,
    ChatRequest, ChatResponse, EmailSource,
    EmailResponse, EmailFull, Attachment,
    HealthResponse, ErrorResponse
)
from backend.api.dependencies import get_search_service, get_chat_service, get_llm_provider
from backend.services.search_service import SearchService
from backend.services.chat_service import ChatService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/search", response_model=SearchResponse)
async def search_emails(
    request: SearchRequest,
    search_service: SearchService = Depends(get_search_service)
):
    """
    Search emails using semantic search.

    Args:
        request: Search request with query and filters

    Returns:
        List of matching email snippets
    """
    try:
        # Convert filters to dict
        filter_dict = None
        if request.filters:
            filter_dict = request.filters.model_dump(exclude_none=True)

        # Perform search
        results = search_service.search(
            query=request.query,
            top_k=request.top_k,
            filters=filter_dict
        )

        # Convert to response model
        email_snippets = [
            EmailSnippet(**result) for result in results
        ]

        return SearchResponse(
            results=email_snippets,
            total=len(email_snippets)
        )

    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    Chat with email assistant using conversational queries.

    Args:
        request: Chat request with message and conversation history

    Returns:
        LLM response with source emails
    """
    try:
        # Convert filters to dict
        filter_dict = None
        if request.filters:
            filter_dict = request.filters.model_dump(exclude_none=True)

        # Convert history to dict
        conversation_history = None
        if request.history:
            conversation_history = [
                msg.model_dump() for msg in request.history
            ]

        # Process chat
        result = chat_service.chat(
            message=request.message,
            conversation_history=conversation_history,
            filters=filter_dict,
            top_k=request.top_k
        )

        # Convert to response model
        sources = [
            EmailSource(**source) for source in result["sources"]
        ]

        return ChatResponse(
            response=result["response"],
            sources=sources,
            num_sources=result["num_sources"]
        )

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/email/{email_id}", response_model=EmailResponse)
async def get_email(
    email_id: str,
    search_service: SearchService = Depends(get_search_service)
):
    """
    Get full email by ID.

    Args:
        email_id: Email ID

    Returns:
        Full email content
    """
    try:
        email_data = search_service.get_email_by_id(email_id)

        if not email_data:
            raise HTTPException(status_code=404, detail="Email not found")

        # Convert attachments
        attachments = [
            Attachment(**att) for att in email_data.get("attachments", [])
        ]

        email_full = EmailFull(
            email_id=email_data["email_id"],
            subject=email_data["subject"],
            sender=email_data["sender"],
            recipients=email_data["recipients"],
            cc=email_data.get("cc", []),
            date=email_data["date"],
            body=email_data["body"],
            attachments=attachments,
            raw_headers=email_data.get("raw_headers", {})
        )

        return EmailResponse(email=email_full)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get email error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check(
    llm_provider = Depends(get_llm_provider)
):
    """
    Health check endpoint.

    Returns:
        Service status
    """
    services = {
        "vector_store": False,
        "llm_provider": False
    }

    try:
        # Test LLM connection
        if hasattr(llm_provider, 'test_connection'):
            services["llm_provider"] = llm_provider.test_connection()
        else:
            # Simple test
            try:
                llm_provider.embed("test")
                services["llm_provider"] = True
            except:
                pass

        # Vector store is assumed healthy if we got this far
        services["vector_store"] = True

        # Overall status
        all_healthy = all(services.values())
        status = "healthy" if all_healthy else "degraded"

        return HealthResponse(
            status=status,
            services=services,
            message="All services operational" if all_healthy else "Some services unavailable"
        )

    except Exception as e:
        logger.error(f"Health check error: {e}")
        return HealthResponse(
            status="unhealthy",
            services=services,
            message=str(e)
        )
