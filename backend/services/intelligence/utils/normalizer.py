import re


class TextNormalizer:
    """
    Utility class for normalizing extracted values.
    """

    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Normalize general text.
        """

        text = text.strip()

        text = re.sub(r"\s+", " ", text)

        return text

    @staticmethod
    def normalize_entity(text: str) -> str:
        """
        Normalize entity names.
        """

        text = TextNormalizer.normalize_text(text)

        return text

    @staticmethod
    def normalize_citation(text: str) -> str:
        """
        Normalize legal citations.
        """

        text = TextNormalizer.normalize_text(text)

        text = re.sub(
            r"\bsection\b",
            "Section",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\barticle\b",
            "Article",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\brule\b",
            "Rule",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\bclause\b",
            "Clause",
            text,
            flags=re.IGNORECASE,
        )

        return text

    @staticmethod
    def normalize_money(text: str) -> str:
        """
        Normalize money strings.
        """

        text = TextNormalizer.normalize_text(text)

        text = text.replace("Rs.", "₹")

        text = text.replace("Rs", "₹")

        text = text.replace("INR", "₹")

        return text

    @staticmethod
    def normalize_case_number(text: str) -> str:
        text = TextNormalizer.normalize_text(text)
        return text

    @staticmethod
    def normalize_date(text: str) -> str:
        return TextNormalizer.normalize_text(text)