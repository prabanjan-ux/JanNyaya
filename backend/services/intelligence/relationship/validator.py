"""
validator.py

Validates extracted relationships.
"""

from typing import List

from .schemas import (
    Relationship,
    RelationshipResult,
)

from .enums import RelationshipType

from services.intelligence.extractors.schemas import Entity


class RelationshipValidator:

    @staticmethod
    def validate(
        relationships: List[Relationship],
        entities: List[Entity],
    ) -> RelationshipResult:

        entity_names = {
            entity.text.strip().lower()
            for entity in entities
        }

        valid_relations = {
            relation.value
            for relation in RelationshipType
        }

        unique = set()

        validated = []

        for relationship in relationships:

            source = relationship.source.strip()

            target = relationship.target.strip()

            relation = relationship.relation.strip()

            # Source must exist

            if source.lower() not in entity_names:
                continue

            # Target must exist

            if target.lower() not in entity_names:
                continue

            # Relation must be valid

            if relation not in valid_relations:
                continue

            # Ignore self loops

            if source.lower() == target.lower():
                continue

            key = (
                source.lower(),
                relation,
                target.lower(),
            )

            if key in unique:
                continue

            unique.add(key)

            validated.append(relationship)

        return RelationshipResult(
            relationships=validated
        )