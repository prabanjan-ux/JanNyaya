"""
merger.py

Utilities for merging simplified document chunks.
"""

from .schemas import (
    SimplificationResponse,
    FinalSimplificationResponse,
    LegalTerm,
)


def merge_responses(
    responses: list[SimplificationResponse],
) -> FinalSimplificationResponse:
    """
    Merge multiple simplified chunk responses into one document.
    """

    if not responses:
        return FinalSimplificationResponse(
            simplified_text="",
            legal_terms=[],
            warnings=[],
        )

    responses = sorted(responses, key=lambda r: r.chunk_id)

    simplified_text = "\n\n".join(
        response.simplified_text.strip()
        for response in responses
        if response.simplified_text.strip()
    ).strip()

    unique_terms: dict[str, LegalTerm] = {}

    for response in responses:
        for term in response.legal_terms:
            key = term.term.strip().lower()

            if key not in unique_terms:
                unique_terms[key] = term

    warnings = list(
        dict.fromkeys(
            warning.strip()
            for response in responses
            for warning in response.warnings
            if warning.strip()
        )
    )

    return FinalSimplificationResponse(
        simplified_text=simplified_text,
        legal_terms=list(unique_terms.values()),
        warnings=warnings,
    )