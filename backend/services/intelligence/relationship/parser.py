import json
import logging

from pydantic import ValidationError

from .schemas import (
    Relationship,
    RelationshipResult,
)

logger = logging.getLogger(__name__)


class RelationshipParser:

    @staticmethod
    def parse(raw_response: str) -> RelationshipResult:


        if not raw_response:
            return RelationshipResult()

        try:

            data = json.loads(raw_response)

        except json.JSONDecodeError:

            logger.exception(
                "Invalid JSON returned by Gemini."
            )

            return RelationshipResult()

        relationships = []

        for item in data.get("relationships", []):

            try:

                relationship = Relationship.model_validate(item)

                relationships.append(relationship)

            except ValidationError:

                logger.exception(
                    "Invalid relationship skipped: %s",
                    item,
                )

        return RelationshipResult(
            relationships=relationships
        )