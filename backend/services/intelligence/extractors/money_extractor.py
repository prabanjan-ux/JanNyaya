from services.intelligence.extractors.schemas import MoneyInfo
from services.intelligence.utils.regex_patterns import MONEY_PATTERN


class MoneyExtractor:

    CURRENCY_MAP = {
        "₹": "INR",
        "Rs": "INR",
        "Rs.": "INR",
        "INR": "INR",
        "$": "USD",
        "USD": "USD",
        "€": "EUR",
        "EUR": "EUR",
    }

    def extract(self, text: str) -> list[MoneyInfo]:

        amounts = []

        for match in MONEY_PATTERN.finditer(text):

            value = match.group().strip()

            currency = self._detect_currency(value)

            amounts.append(
                MoneyInfo(
                    amount=value,
                    currency=currency,
                )
            )

        return self._remove_duplicates(amounts)

    def _detect_currency(self, amount: str) -> str | None:


        for symbol, currency in self.CURRENCY_MAP.items():
            if amount.startswith(symbol):
                return currency

        return None

    @staticmethod
    def _remove_duplicates(
        amounts: list[MoneyInfo],
    ) -> list[MoneyInfo]:

        seen = set()
        unique = []

        for amount in amounts:

            key = amount.amount.lower()

            if key not in seen:
                seen.add(key)
                unique.append(amount)

        return unique
