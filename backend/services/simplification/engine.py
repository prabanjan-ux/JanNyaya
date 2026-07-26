from __future__ import annotations

import os

from .llm_service import LLMService
from .simplifier import Simplifier
from .schemas import SimplificationRequest
from .merger import merge_responses


class SimplificationEngine:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not found.")

        llm = LLMService(api_key)

        self.simplifier = Simplifier(llm)

    def simplify_document(self, enriched_document: dict) -> dict:
        """
        Simplify an entire document.

        Returns
        -------
        {
            "simplified_text": "...",
            "legal_terms": [...],
            "warnings": [...]
        }
        """

        requests = []

        document_type = (
            enriched_document.get("legal_domain")
            or "Legal Document"
        )

        for index, chunk in enumerate(enriched_document["chunks"]):

            requests.append(
                SimplificationRequest(
                    chunk_id=index,
                    text=chunk["text"],
                    document_type=document_type,
                    metadata=chunk.get("metadata", {})
                )
            )

        responses = self.simplifier.simplify_chunks(requests)

        merged = merge_responses(responses)

        return {
            "simplified_text": merged.simplified_text,

            "legal_terms": [
                {
                    "term": term.term,
                    "meaning": term.meaning
                }
                for term in merged.legal_terms
            ],

            "warnings": merged.warnings,
        }