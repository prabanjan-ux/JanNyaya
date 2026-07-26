from .neo4j_service import Neo4jService


class KnowledgeGraphExporter:

    def __init__(
        self,
        neo4j_service: Neo4jService,
    ):

        self.neo4j = neo4j_service

    def export(self) -> dict:

        records = self.neo4j.get_graph()

        nodes = {}

        edges = []

        for record in records:

            source = record["a"]

            target = record["b"]

            relation = record["r"]

            source_id = source["id"]

            target_id = target["id"]

            if source_id not in nodes:

                nodes[source_id] = {

                    "id": source_id,

                    "label": source["label"],

                    "type": source["type"],

                    "chunk_id": source.get(
                        "chunk_id"
                    ),

                    "confidence": source.get(
                        "confidence"
                    ),
                }

            if target_id not in nodes:

                nodes[target_id] = {

                    "id": target_id,

                    "label": target["label"],

                    "type": target["type"],

                    "chunk_id": target.get(
                        "chunk_id"
                    ),

                    "confidence": target.get(
                        "confidence"
                    ),
                }

            edges.append(

                {

                    "source": source_id,

                    "target": target_id,

                    "relation": relation["relation"],

                    "confidence": relation.get(
                        "confidence"
                    ),

                    "evidence": relation.get(
                        "evidence"
                    ),

                    "chunk_id": relation.get(
                        "chunk_id"
                    ),

                }

            )

        return {

            "nodes": list(nodes.values()),

            "edges": edges,

        }