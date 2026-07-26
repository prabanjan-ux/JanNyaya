from services.intelligence.extractors.schemas import (
    IntelligenceResult,
)

from services.intelligence.relationship.schemas import (
    RelationshipResult,
)

from .schemas import (
    GraphNode,
    GraphEdge,
    KnowledgeGraph,
)


class KnowledgeGraphBuilder:

    @staticmethod
    def build(
        intelligence: IntelligenceResult,
        relationships: RelationshipResult,
    ) -> KnowledgeGraph:

        graph = KnowledgeGraph()

        node_lookup = {}

        # ----------------------------------------
        # Build Nodes
        # ----------------------------------------

        for entity in intelligence.entities:

            key = entity.text.strip().lower()

            if key in node_lookup:
                continue

            node = GraphNode(

                id=key,

                label=entity.text,

                type=entity.label,

                chunk_id=entity.chunk_id,

                confidence=entity.confidence,

            )

            graph.nodes.append(node)

            node_lookup[key] = node.id

        # ----------------------------------------
        # Build Edges
        # ----------------------------------------

        for relationship in relationships.relationships:

            source = relationship.source.strip().lower()

            target = relationship.target.strip().lower()

            if source not in node_lookup:
                continue

            if target not in node_lookup:
                continue

            edge = GraphEdge(

                source=node_lookup[source],

                target=node_lookup[target],

                relation=relationship.relation,

                confidence=relationship.confidence,

                evidence=relationship.evidence,

                chunk_id=relationship.chunk_id,

            )

            graph.edges.append(edge)

        return graph