"""
validator.py

Validates the generated Knowledge Graph.
"""

from .schemas import (
    GraphEdge,
    GraphNode,
    KnowledgeGraph,
)


class KnowledgeGraphValidator:

    @staticmethod
    def validate(
        graph: KnowledgeGraph,
    ) -> KnowledgeGraph:

        valid_nodes = []

        valid_edges = []

        node_ids = set()

        edge_keys = set()

        # ----------------------------------------
        # Validate Nodes
        # ----------------------------------------

        for node in graph.nodes:

            if not node.id.strip():
                continue

            if node.id in node_ids:
                continue

            node_ids.add(node.id)

            valid_nodes.append(node)

        # ----------------------------------------
        # Validate Relationships
        # ----------------------------------------

        for edge in graph.edges:

            if edge.source not in node_ids:
                continue

            if edge.target not in node_ids:
                continue

            if edge.source == edge.target:
                continue

            key = (
                edge.source,
                edge.relation,
                edge.target,
            )

            if key in edge_keys:
                continue

            edge_keys.add(key)

            valid_edges.append(edge)

        return KnowledgeGraph(

            nodes=valid_nodes,

            edges=valid_edges,

        )