"""
schemas.py

Pydantic models for the JanNyaya Simplification Engine.
"""

from typing import Any

from pydantic import BaseModel, Field


# ==========================================================
# Legal Term
# ==========================================================

class LegalTerm(BaseModel):
    """
    Represents a legal term and its simplified explanation.
    """

    term: str = Field(
        ...,
        description="Original legal term."
    )

    meaning: str = Field(
        ...,
        description="Simple explanation of the legal term."
    )


# ==========================================================
# Simplification
# ==========================================================

class SimplificationRequest(BaseModel):
    """
    Input for simplifying a single document chunk.
    """

    chunk_id: int

    text: str

    document_type: str

    metadata: dict[str, Any] = Field(default_factory=dict)


class SimplificationResponse(BaseModel):
    """
    Simplified output for a single chunk.
    """

    chunk_id: int

    simplified_text: str

    legal_terms: list[LegalTerm] = Field(default_factory=list)

    warnings: list[str] = Field(default_factory=list)

    metadata: dict[str, Any] = Field(default_factory=dict)


# ==========================================================
# Final Response
# ==========================================================

class FinalSimplificationResponse(BaseModel):
    """
    Final merged response returned to the client.
    """

    simplified_text: str

    legal_terms: list[LegalTerm] = Field(default_factory=list)

    warnings: list[str] = Field(default_factory=list)