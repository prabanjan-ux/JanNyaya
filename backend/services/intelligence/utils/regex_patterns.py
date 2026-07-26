"""
regex_patterns.py

Reusable regular expression patterns for legal information extraction.
"""

import re


# ==========================================================
# Section References
# ==========================================================

SECTION_PATTERN = re.compile(
    r"\bSection\s+\d+[A-Za-z0-9()/-]*\b",
    re.IGNORECASE,
)

ARTICLE_PATTERN = re.compile(
    r"\bArticle\s+\d+[A-Za-z0-9()/-]*\b",
    re.IGNORECASE,
)

RULE_PATTERN = re.compile(
    r"\bRule\s+\d+[A-Za-z0-9()/-]*\b",
    re.IGNORECASE,
)

CLAUSE_PATTERN = re.compile(
    r"\bClause\s+\d+[A-Za-z0-9()/-]*\b",
    re.IGNORECASE,
)


# ==========================================================
# Acts
# ==========================================================

ACT_PATTERN = re.compile(
    r"\b([A-Z][A-Za-z,&()\-\s]+ Act(?:,?\s*\d{4})?)\b"
)


# ==========================================================
# Dates
# ==========================================================

DATE_PATTERNS = [

    re.compile(
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"
    ),

    re.compile(
        r"\b\d{1,2}-\d{1,2}-\d{2,4}\b"
    ),

    re.compile(
        r"\b\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
        re.IGNORECASE,
    ),

    re.compile(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
        re.IGNORECASE,
    ),
]


# ==========================================================
# Currency
# ==========================================================

MONEY_PATTERN = re.compile(
    r"(₹|Rs\.?|INR|USD|\$|EUR|€)\s?\d[\d,]*(?:\.\d+)?",
    re.IGNORECASE,
)


# ==========================================================
# Case Numbers
# ==========================================================

CASE_NUMBER_PATTERNS = [

    re.compile(
        r"\b(?:WP|W\.P\.|C\.C\.|Crl\.A\.|O\.S\.|FIR|Appeal|Suit)\s*No\.?\s*[A-Za-z0-9./-]+\b",
        re.IGNORECASE,
    ),

    re.compile(
        r"\b[A-Z]{1,5}\s*\d+/\d{4}\b"
    ),
]