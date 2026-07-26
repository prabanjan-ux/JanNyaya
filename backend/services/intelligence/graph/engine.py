from services.intelligence.extractors.schemas import (
    IntelligenceResult,
)

from services.intelligence.relationship.schemas import (
    RelationshipResult,
)

from .builder import KnowledgeGraphBuilder
from .validator import KnowledgeGraphValidator
from .schemas import KnowledgeGraph


class KnowledgeGraphEngine:

    def __init__(self):

        self.builder = KnowledgeGraphBuilder()

        self.validator = KnowledgeGraphValidator()

    def process(
        self,
        intelligence: IntelligenceResult,
        relationships: RelationshipResult,
    ) -> KnowledgeGraph:

        graph = self.builder.build(

            intelligence=intelligence,

            relationships=relationships,

        )

        graph = self.validator.validate(
            graph
        )

        return graph
