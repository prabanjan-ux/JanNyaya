from typing import Optional
from pydantic import BaseModel, Field


class Relationship(BaseModel):
    """
    Represents a semantic relationship between two entities.
    """

    source: str = Field(
        ...,
        description="Source entity"
    )

    relation: str = Field(
        ...,
        description="Relationship type"
    )

    target: str = Field(
        ...,
        description="Target entity"
    )

    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="LLM confidence"
    )

    evidence: Optional[str] = Field(
        default=None,
        description="Supporting sentence from the document"
    )

    chunk_id: Optional[int] = Field(
        default=None,
        description="Chunk where this relationship was extracted"
    )


class RelationshipResult(BaseModel):

    relationships: list[Relationship] = Field(default_factory=list)