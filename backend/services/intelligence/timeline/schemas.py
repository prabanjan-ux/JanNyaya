from typing import List, Optional

from pydantic import BaseModel, Field


class TimelineEvent(BaseModel):
    date: str = Field(
        ...,
        description="Normalized date (YYYY-MM-DD)"
    )

    title: str = Field(
        ...,
        description="Short title of the event"
    )

    description: Optional[str] = Field(
        default=None,
        description="Detailed description"
    )

    entities: List[str] = Field(
        default_factory=list,
        description="Entities involved"
    )

    relationship: Optional[str] = Field(
        default=None,
        description="Relationship associated with the event"
    )

    chunk_id: Optional[int] = Field(
        default=None,
        description="Source chunk"
    )


class TimelineResult(BaseModel):

    events: List[TimelineEvent] = Field(
        default_factory=list
    )