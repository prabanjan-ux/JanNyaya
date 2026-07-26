from typing import List

from services.intelligence.extractors.schemas import Entity

from .extractor import RelationshipExtractor
from .parser import RelationshipParser
from .validator import RelationshipValidator
from .schemas import RelationshipResult


class RelationshipEngine:
    """
    Orchestrates the complete relationship extraction pipeline.
    """

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.5-flash-lite",
    ):

        self.extractor = RelationshipExtractor(
            api_key=api_key,
            model_name=model_name,
        )

        self.parser = RelationshipParser()

        self.validator = RelationshipValidator()

    def process(
        self,
        text: str,
        entities: List[Entity],
        chunk_id: int,
    ) -> RelationshipResult:

        raw_response = self.extractor.extract(
            text=text,
            entities=entities,
        )

        if raw_response is None:
            return RelationshipResult()

        parsed_result = self.parser.parse(raw_response)

        validated_result = self.validator.validate(
            relationships=parsed_result.relationships,
            entities=entities,
        )

        # Preserve provenance
        for relationship in validated_result.relationships:
            relationship.chunk_id = chunk_id

        return validated_result