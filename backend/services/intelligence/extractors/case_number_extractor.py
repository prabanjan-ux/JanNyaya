from services.intelligence.extractors.schemas import CaseNumber
from services.intelligence.utils.regex_patterns import CASE_NUMBER_PATTERNS


class CaseNumberExtractor:

    def extract(self, text: str) -> list[CaseNumber]:

        case_numbers = []

        for pattern in CASE_NUMBER_PATTERNS:

            for match in pattern.finditer(text):

                case_numbers.append(
                    CaseNumber(
                        value=match.group().strip()
                    )
                )

        return self._remove_duplicates(case_numbers)

    @staticmethod
    def _remove_duplicates(
        case_numbers: list[CaseNumber],
    ) -> list[CaseNumber]:

        seen = set()
        unique = []

        for case in case_numbers:

            key = case.value.lower()

            if key not in seen:
                seen.add(key)
                unique.append(case)

        return unique
