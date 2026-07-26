from typing import Any, Optional

from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    """
    Represents an entity node in the knowledge graph.
    """

    id: str

    label: str

    type: str

    chunk_id: Optional[int] = None

    confidence: Optional[float] = None

    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    """
    Represents a relationship between two nodes.
    """

    source: str

    target: str

    relation: str

    confidence: float = 1.0

    evidence: Optional[str] = None

    chunk_id: Optional[int] = None

    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeGraph(BaseModel):
    """
    Complete graph.
    """

    nodes: list[GraphNode] = Field(default_factory=list)

    edges: list[GraphEdge] = Field(default_factory=list)