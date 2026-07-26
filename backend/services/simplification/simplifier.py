from .llm_service import LLMService
from .prompts import (
    SYSTEM_PROMPT,
    CHUNK_PROMPT,
    SIMPLIFICATION_SCHEMA,
)
from .schemas import (
    SimplificationRequest,
    SimplificationResponse,
)


class Simplifier:

    def __init__(self, llm: LLMService):
        self.llm = llm

    def simplify_chunk(
        self,
        request: SimplificationRequest,
    ) -> SimplificationResponse:

        if not request.text.strip():
            return SimplificationResponse(
                chunk_id=request.chunk_id,
                simplified_text="",
                legal_terms=[],
                warnings=["Empty chunk"],
                metadata=request.metadata,
            )

        prompt = CHUNK_PROMPT.format(
            document_type=request.document_type,
            text=request.text,
        )

        response = self.llm.generate_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            response_schema=SIMPLIFICATION_SCHEMA,
        )

        response.setdefault("simplified_text", "")
        response.setdefault("legal_terms", [])
        response.setdefault("warnings", [])

        response["simplified_text"] = (
            response["simplified_text"].strip()
        )

        return SimplificationResponse.model_validate(
            {
                **response,
                "chunk_id": request.chunk_id,
                "metadata": request.metadata,
            }
        )

    def simplify_chunks(
        self,
        requests: list[SimplificationRequest],
    ) -> list[SimplificationResponse]:
        """
        Simplify multiple document chunks.
        """

        responses: list[SimplificationResponse] = []

        for request in requests:
            responses.append(
                self.simplify_chunk(request)
            )

        return responses