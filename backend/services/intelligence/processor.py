import os

from .config import LLM

from services.intelligence.extractors.engine import IntelligenceEngine
from services.intelligence.relationship.engine import (RelationshipEngine,)
from services.intelligence.relationship.schemas import (RelationshipResult,)
from services.intelligence.timeline.engine import (TimelineEngine,)
from services.intelligence.graph.engine import (KnowledgeGraphEngine,)

class IntelligenceProcessor:

    def __init__(self):

        self.intelligence_engine = IntelligenceEngine()

        self.relationship_engine = RelationshipEngine(
            api_key=os.getenv("GEMINI_API_KEY"),
            model_name=LLM.MODEL_NAME,
        )

        self.timeline_engine = TimelineEngine()

        self.graph_engine = KnowledgeGraphEngine()

    def process(self, chunks):

        intelligence = self.intelligence_engine.process(chunks)

        relationships = RelationshipResult()

        # for chunk in chunks:
        #
        #     chunk_entities = [
        #         entity
        #         for entity in intelligence.entities
        #         if str(entity.chunk_id) == str(chunk["chunk_id"])
        #     ]
        #
        #     result = self.relationship_engine.process(
        #         text=chunk["text"],
        #         entities=chunk_entities,
        #         chunk_id=int(chunk["chunk_id"]),
        #     )
        #
        #     relationships.relationships.extend(
        #         result.relationships
        #     )

        for chunk in chunks:
            chunk_entities = [
                entity
                for entity in intelligence.entities
                if str(entity.chunk_id) == str(chunk["chunk_id"])
            ]

            print(
                f"Chunk {chunk['chunk_id']} -> "
                f"{len(chunk_entities)} entities"
            )

            result = self.relationship_engine.process(
                text=chunk["text"],
                entities=chunk_entities,
                chunk_id=int(chunk["chunk_id"]),
            )

            print(
                f"Relationships found: "
                f"{len(result.relationships)}"
            )

            relationships.relationships.extend(
                result.relationships
            )

        timeline = self.timeline_engine.process(
            dates=intelligence.dates,
            relationships=relationships,
        )

        graph = self.graph_engine.process(
            intelligence=intelligence,
            relationships=relationships,
        )

        return {
            "intelligence": intelligence,
            "relationships": relationships,
            "timeline": timeline,
            "graph": graph,
        }