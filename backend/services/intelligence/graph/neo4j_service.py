from neo4j import GraphDatabase

from .cypher import CypherQueries
from .schemas import (
    KnowledgeGraph,
)
from .config import Neo4jConfig



class Neo4jService:

    def __init__(
        self,
        uri: str,
        username: str,
        password: str,
    ):

        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password),
        )

    # --------------------------------------------------

    def close(self):

        self.driver.close()

    # --------------------------------------------------

    def clear_graph(self):

        with self.driver.session(database=Neo4jConfig.DATABASE) as session:

            session.run(
                CypherQueries.CLEAR_GRAPH
            )

    # --------------------------------------------------

    def save_graph(
        self,
        graph: KnowledgeGraph,
    ):

        with self.driver.session(database=Neo4jConfig.DATABASE) as session:

            # -----------------------------
            # Save Nodes
            # -----------------------------

            for node in graph.nodes:

                session.run(

                    CypherQueries.MERGE_NODE,

                    id=node.id,

                    label=node.label,

                    type=node.type,

                    chunk_id=node.chunk_id,

                    confidence=node.confidence,

                )

            # -----------------------------
            # Save Relationships
            # -----------------------------

            for edge in graph.edges:

                session.run(

                    CypherQueries.MERGE_RELATIONSHIP,

                    source=edge.source,

                    target=edge.target,

                    relation=edge.relation,

                    confidence=edge.confidence,

                    evidence=edge.evidence,

                    chunk_id=edge.chunk_id,

                )

    # --------------------------------------------------

    def execute(
        self,
        query: str,
        **parameters,
    ):

        with self.driver.session(database=Neo4jConfig.DATABASE) as session:

            result = session.run(
                query,
                **parameters,
            )

            return list(result)

    # --------------------------------------------------

    def get_graph(self):

        return self.execute(
            CypherQueries.GET_GRAPH
        )

    # --------------------------------------------------

    def get_neighbors(
        self,
        entity_id: str,
    ):

        return self.execute(

            CypherQueries.GET_NEIGHBORS,

            id=entity_id,

        )