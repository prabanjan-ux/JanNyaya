from typing import List

from .schemas import RelationshipResult
from .enums import RelationshipType
from services.intelligence.extractors.schemas import Entity


class RelationshipPromptBuilder:

    @staticmethod
    def build(
        text: str,
        entities: List[Entity]
    ) -> str:
        """
        Build a structured prompt for Gemini.
        """

        entity_list = "\n".join(
            f"- {entity.text} ({entity.label})"
            for entity in entities
        )

        allowed_relations = "\n".join(
            f"- {relation.value}"
            for relation in RelationshipType
        )

        prompt = f"""
You are a legal relationship extraction system.

Your task is to identify semantic relationships ONLY between the provided entities.

Document:

{text}

-------------------------------------

Detected Entities:

{entity_list}

-------------------------------------

Allowed Relationship Types:

{allowed_relations}

-------------------------------------

Rules:

1. Only use the provided entities.
2. Do NOT invent new entities.
3. Use ONLY the allowed relationship types.
4. If no relationship exists, return an empty list.
5. Return ONLY valid JSON.
6. Do NOT explain anything.
7. Do NOT use markdown.
8. Confidence must be between 0 and 1.
9. Evidence should be copied exactly from the document.

Return this format:

{{
    "relationships": [
        {{
            "source": "John Doe",
            "relation": "EMPLOYED_BY",
            "target": "ABC Pvt Ltd",
            "confidence": 0.95,
            "evidence": "John Doe joined ABC Pvt Ltd."
        }}
    ]
}}
"""

        return prompt