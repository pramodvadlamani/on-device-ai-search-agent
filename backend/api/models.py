"""Pydantic models for API request/response validation."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# Search Models

class SearchFilters(BaseModel):
    """Email search filters."""
    sender: Optional[str] = None
    recipient: Optional[str] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    has_attachments: Optional[bool] = None


class SearchRequest(BaseModel):
    """Search request payload."""
    query: str = Field(..., min_length=1, description="Search query")
    top_k: Optional[int] = Field(10, ge=1, le=50, description="Number of results")
    filters: Optional[SearchFilters] = None


class EmailSnippet(BaseModel):
    """Email snippet in search results."""
    email_id: str
    subject: str
    sender: str
    recipients: List[str]
    date: str
    snippet: str
    score: float
    has_attachments: bool
    attachments: List[Dict[str, str]]


class SearchResponse(BaseModel):
    """Search response."""
    results: List[EmailSnippet]
    total: int


# Chat Models

class Message(BaseModel):
    """Chat message."""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class ChatRequest(BaseModel):
    """Chat request payload."""
    message: str = Field(..., min_length=1, description="User message")
    history: Optional[List[Message]] = Field(default=[], description="Conversation history")
    filters: Optional[SearchFilters] = None
    top_k: Optional[int] = Field(10, ge=1, le=50, description="Number of emails for context")


class EmailSource(BaseModel):
    """Email source reference."""
    email_id: str
    subject: str
    sender: str
    date: str
    snippet: str
    score: float


class ChatResponse(BaseModel):
    """Chat response."""
    response: str
    sources: List[EmailSource]
    num_sources: int


# Email Models

class Attachment(BaseModel):
    """Email attachment."""
    name: str
    type: str


class EmailFull(BaseModel):
    """Full email data."""
    email_id: str
    subject: str
    sender: str
    recipients: List[str]
    cc: List[str]
    date: str
    body: str
    attachments: List[Attachment]
    raw_headers: Optional[Dict[str, str]] = {}


class EmailResponse(BaseModel):
    """Single email response."""
    email: Optional[EmailFull]


# Health Check

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    services: Dict[str, bool]
    message: Optional[str] = None


# Error Response

class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
