from typing import Any

from pydantic import BaseModel, Field


class Entity(BaseModel):
    text: str
    label: str
    start: int | None = None
    end: int | None = None
    confidence: float | None = None
    chunk_id: int | None = None

class DateInfo(BaseModel):
    original: str
    normalized: str | None = None
    chunk_id: int | None = None

class MoneyInfo(BaseModel):
    amount: str
    currency: str | None = None
    chunk_id: int | None = None

class Citation(BaseModel):
    type: str
    value: str
    chunk_id: int | None = None

class CaseNumber(BaseModel):
    value: str
    chunk_id: int | None = None

class ChunkIntelligence(BaseModel):

    chunk_id: int
    entities: list[Entity] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    dates: list[DateInfo] = Field(default_factory=list)
    money: list[MoneyInfo] = Field(default_factory=list)
    case_numbers: list[CaseNumber] = Field(default_factory=list)

class IntelligenceResult(BaseModel):
    entities: list[Entity] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    dates: list[DateInfo] = Field(default_factory=list)
    money: list[MoneyInfo] = Field(default_factory=list)
    case_numbers: list[CaseNumber] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)