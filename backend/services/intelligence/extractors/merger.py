from services.intelligence.extractors.schemas import (
    ChunkIntelligence,
    IntelligenceResult,
)


class IntelligenceMerger:

    def merge(
        self,
        chunk_results: list[ChunkIntelligence],
    ) -> IntelligenceResult:

        result = IntelligenceResult()

        entity_keys = set()
        citation_keys = set()
        date_keys = set()
        money_keys = set()
        case_keys = set()

        for chunk in chunk_results:
            for entity in chunk.entities:

                key = (
                    entity.label.lower(),
                    entity.text.lower(),
                )

                if key not in entity_keys:
                    entity_keys.add(key)
                    entity.chunk_id = chunk.chunk_id
                    result.entities.append(entity)

            # -----------------------------
            # Citations
            # -----------------------------
            for citation in chunk.citations:

                key = (
                    citation.type.lower(),
                    citation.value.lower(),
                )

                if key not in citation_keys:
                    citation_keys.add(key)
                    citation.chunk_id = chunk.chunk_id
                    result.citations.append(citation)

            # -----------------------------
            # Dates
            # -----------------------------
            for date in chunk.dates:

                key = date.normalized or date.original

                if key not in date_keys:
                    date_keys.add(key)
                    date.chunk_id=chunk.chunk_id
                    result.dates.append(date)

            # -----------------------------
            # Money
            # -----------------------------
            for money in chunk.money:

                key = money.amount.lower()

                if key not in money_keys:
                    money_keys.add(key)
                    money.chunk_id=chunk.chunk_id
                    result.money.append(money)

            # -----------------------------
            # Case Numbers
            # -----------------------------
            for case in chunk.case_numbers:

                key = case.value.lower()

                if key not in case_keys:
                    case_keys.add(key)
                    case.chunk_id = chunk.chunk_id
                    result.case_numbers.append(case)

        return result