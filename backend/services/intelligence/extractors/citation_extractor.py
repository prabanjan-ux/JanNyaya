
from services.intelligence.extractors.schemas import Citation
from services.intelligence.utils.regex_patterns import (
    ACT_PATTERN,
    ARTICLE_PATTERN,
    CLAUSE_PATTERN,
    RULE_PATTERN,
    SECTION_PATTERN,
)


class CitationExtractor:
    def extract(self, text: str) -> list[Citation]:

        citations = []

        for match in SECTION_PATTERN.finditer(text):
            citations.append(
                Citation(
                    type="SECTION",
                    value=match.group().strip()
                )
            )

        for match in ARTICLE_PATTERN.finditer(text):
            citations.append(
                Citation(
                    type="ARTICLE",
                    value=match.group().strip()
                )
            )

        for match in RULE_PATTERN.finditer(text):
            citations.append(
                Citation(
                    type="RULE",
                    value=match.group().strip()
                )
            )

        for match in CLAUSE_PATTERN.finditer(text):
            citations.append(
                Citation(
                    type="CLAUSE",
                    value=match.group().strip()
                )
            )

        for match in ACT_PATTERN.finditer(text):
            citations.append(
                Citation(
                    type="ACT",
                    value=match.group().strip()
                )
            )

        return self._remove_duplicates(citations)

    @staticmethod
    def _remove_duplicates(
        citations: list[Citation],
    ) -> list[Citation]:

        seen = set()
        unique = []

        for citation in citations:

            key = (
                citation.type,
                citation.value.lower(),
            )

            if key not in seen:
                seen.add(key)
                unique.append(citation)

        return unique

