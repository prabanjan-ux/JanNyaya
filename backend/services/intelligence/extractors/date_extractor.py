from dateparser import parse

from services.intelligence.extractors.schemas import DateInfo
from services.intelligence.utils.regex_patterns import DATE_PATTERNS


class DateExtractor:

    def extract(self, text: str) -> list[DateInfo]:
        dates = []

        for pattern in DATE_PATTERNS:

            for match in pattern.finditer(text):

                original = match.group().strip()

                parsed = parse(
                    original,
                    settings={
                        "DATE_ORDER": "DMY",
                        "PREFER_DAY_OF_MONTH": "first",
                    },
                )

                normalized = (
                    parsed.strftime("%Y-%m-%d")
                    if parsed
                    else None
                )

                dates.append(
                    DateInfo(
                        original=original,
                        normalized=normalized,
                    )
                )

        return self._remove_duplicates(dates)

    @staticmethod
    def _remove_duplicates(
        dates: list[DateInfo],
    ) -> list[DateInfo]:

        seen = set()
        unique = []

        for date in dates:

            key = date.original.lower()

            if key not in seen:
                seen.add(key)
                unique.append(date)

        return unique
