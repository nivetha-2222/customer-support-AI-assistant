"""
Module: models
Pydantic data models for structured LLM responses.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ResponseStatus(str, Enum):
    """Status indicating how the customer question was handled."""
    ANSWERED = "answered"
    FALLBACK = "fallback"
    CLARIFICATION_NEEDED = "clarification_needed"


class SupportResponse(BaseModel):
    """
    Structured output returned by the Customer Support Assistant.
    """
    answer: str = Field(
        description="The polite, helpful customer-facing response."
    )
    status: ResponseStatus = Field(
        description=(
            "Set to 'answered' if answered using the FAQ dataset. "
            "Set to 'fallback' if the FAQ does not contain the answer. "
            "Set to 'clarification_needed' if the user's question is too vague."
        )
    )
    source_faq_id: Optional[str] = Field(
        default=None,
        description="The ID of the FAQ item used (e.g. 'faq_returns_01'), or null if fallback."
    )
    reasoning: str = Field(
        description="Brief 1-sentence internal explanation of why this status was chosen."
    )
