from __future__ import annotations

import re
from collections import Counter
from typing import List, Optional, Dict, Any, Tuple


# --------------------------------------------------------------------------- #
# Noise filtering
# --------------------------------------------------------------------------- #

_NOISE_PATTERNS = [
    r"^Page\s+\d+",
    r"^Page\s+\d+\s+of\s+\d+",
    r"^\d+$",
    r"^[\W_]+$",
    r"^www\.",
    r"^http",
    r"^Phone:",
    r"^Fax:",
    r"^Email:",
    r"^P\.?O\.?",
    r"^Downloaded",
    r"^Generated",
    r"^Confidential$",
    r"^Draft$",
    r"^undefined$",
]


def is_noise(line: str) -> bool:
    """True if a line is boilerplate/junk rather than real content."""
    line = line.strip()
    if not line:
        return True
    return any(re.match(pattern, line, re.IGNORECASE) for pattern in _NOISE_PATTERNS)


# --------------------------------------------------------------------------- #
# False-positive ("looks like a header but isn't") filtering
# --------------------------------------------------------------------------- #

_ADDRESS_OR_PARTY_PATTERNS = [
    r"\bS/O\b", r"\bD/O\b", r"\bW/O\b", r"\bR/O\b",
    r"\bC/O\b",
    r"\bRO\s", r"^RO\b",
    r"\bWARD\s+NO\b",
    r"\bDIST(RICT)?\b",
    r"\bPIN\b",
    r"\bPO\s+AND\s+PS\b",
    r"^\s*PS\b",
    r"\bVERSUS\b", r"^VS\.?\b",
    r"\bPETITIONER\s*(NO\.?)?\s*\d*\b.*:",
    r"\bRESPONDENT\s*(NO\.?)?\s*\d*\b.*:",
    r"\bRESIDENT\s+OF\b",
    r"\bVILL(AGE)?\b",
    r"\bTALUK(A)?\b",
    r"^\d{6}$",  # bare postal code
]

_ADDRESS_OR_PARTY_RE = re.compile(
    "|".join(_ADDRESS_OR_PARTY_PATTERNS), re.IGNORECASE
)


def is_address_or_party_fragment(text: str) -> bool:
    """
    True if the text is (part of) a party/address recital rather than a
    genuine document or section heading. Hard filter: if it matches, the
    line can never be promoted to a section header.
    """
    text = text.strip()
    if not text:
        return False
    return bool(_ADDRESS_OR_PARTY_RE.search(text))


# --------------------------------------------------------------------------- #
# Legal heading recognition
# --------------------------------------------------------------------------- #

_STRUCTURAL_HEADING_RE = re.compile(
    r"^(ARTICLE|SECTION|CLAUSE|SCHEDULE|ANNEXURE|ANNEX|EXHIBIT|APPENDIX|PART|CHAPTER|RECITAL)"
    r"\s+([IVXLCDM]+|\d+[A-Za-z]?)\b",
    re.IGNORECASE,
)

_NUMBERED_HEADING_RE = re.compile(r"^\d+(\.\d+)*[.)]?\s+\S")
_ROMAN_HEADING_RE = re.compile(r"^[IVXLC]+\.\s+\S")
_LETTERED_CLAUSE_RE = re.compile(r"^\(?[a-zA-Z]\)\s+\S")

_LEGAL_OPENER_RE = re.compile(
    r"^(WHEREAS|NOW[,]?\s+THEREFORE|IN\s+WITNESS\s+WHEREOF|"
    r"KNOW\s+ALL\s+MEN\s+BY\s+THESE\s+PRESENTS|IT\s+IS\s+HEREBY\s+AGREED|"
    r"NOW\s+THIS\s+DEED\s+WITNESSETH|BE\s+IT\s+RESOLVED)\b",
    re.IGNORECASE,
)

# Generic legal/structural vocabulary -- also doubles as a fallback label
# source for topic-shift boundaries that have no explicit header (see
# `auto_topic_label` below). Order matters: earlier entries win when a
# block matches more than one.
_LEGAL_KEYWORDS = [
    "definitions", "background", "recitals", "scope", "purpose",
    "parties", "payment", "fees", "consideration", "confidentiality",
    "termination", "liability", "indemnity", "indemnification",
    "warranty", "warranties", "representations", "governing law",
    "jurisdiction", "dispute resolution", "arbitration", "notices",
    "force majeure", "severability", "assignment", "entire agreement",
    "counterparts", "amendment", "waiver", "miscellaneous",
    "appendix", "annex", "schedule", "exhibit",
    "facts of the case", "grounds", "prayer", "relief sought",
    "questions of law", "issues for consideration", "evidence",
    "witness", "cross-examination", "findings", "reasoning", "analysis",
    "order", "judgment", "judgement", "held", "conclusion",
    "preamble", "operative part",
]


def clean_title(title: str) -> str:
    """Strip trailing page-number noise and normalize whitespace in a title."""
    title = re.sub(r"Page\s+\d+.*", "", title, flags=re.IGNORECASE)
    title = re.sub(r"\s+", " ", title)
    return title.strip()


def header_score(text: str) -> float:
    """
    Score how likely `text` is to be a genuine section heading.
    """
    text = text.strip()
    if not text:
        return 0.0
    if is_noise(text):
        return 0.0
    if is_address_or_party_fragment(text):
        return 0.0

    score = 0.0
    word_count = len(text.split())

    if len(text) <= 120:
        score += 0.08
    if word_count <= 12:
        score += 0.08
    if text.isupper():
        score += 0.18
    if text.endswith(":"):
        score += 0.15
    if text[-1] not in ".;,":
        score += 0.08

    if _STRUCTURAL_HEADING_RE.match(text):
        score += 0.45
    elif _NUMBERED_HEADING_RE.match(text):
        score += 0.30
    elif _ROMAN_HEADING_RE.match(text):
        score += 0.25
    elif _LETTERED_CLAUSE_RE.match(text) and word_count <= 15:
        score += 0.15

    if _LEGAL_OPENER_RE.match(text):
        score += 0.35

    lower = text.lower()
    if any(keyword in lower for keyword in _LEGAL_KEYWORDS):
        score += 0.20

    return min(score, 1.0)


def auto_threshold(paragraphs: List[str]) -> float:
    """Pick a header-score threshold based on how header-dense the doc is."""
    if not paragraphs:
        return 0.5
    scores = [header_score(p) for p in paragraphs]
    header_ratio = sum(score > 0.4 for score in scores) / len(scores)
    if header_ratio > 0.20:
        return 0.65
    if header_ratio < 0.05:
        return 0.35
    return 0.50


def auto_topic_label(text: str) -> Optional[str]:
    """
    Best-effort label for a chunk boundary that was created by a topic
    shift rather than a real header. Scans the block for known legal
    vocabulary and returns a title-cased label. Returns None if nothing
    matches, so the caller can fall back to a generic placeholder.
    """
    lower = text.lower()
    for keyword in _LEGAL_KEYWORDS:
        if keyword in lower:
            return keyword.title()
    return None


# --------------------------------------------------------------------------- #
# Lightweight lexical similarity (topic-shift proxy)
# --------------------------------------------------------------------------- #
#
# This is intentionally NOT an embedding model. This chunker runs upstream
# of the RAG pipeline's own embedding stage, so pulling in a model here
# would be a heavy, redundant dependency just to decide where to cut text.
# A term-frequency cosine similarity is enough to detect the kind of
# vocabulary shift that separates "Facts" from "Arguments" from "Order" in
# a legal document -- each section tends to reuse its own vocabulary
# (witness names, statute references, procedural verbs) even when there's
# no explicit heading announcing the change.
#
# If stronger semantic detection is ever needed, swap `_similarity()`
# for an embedding-based cosine similarity without touching anything else
# in this module -- it's the only function that would need to change.

_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "at", "by",
    "for", "with", "as", "is", "are", "was", "were", "be", "been", "being",
    "that", "this", "these", "those", "it", "its", "he", "she", "they",
    "his", "her", "their", "him", "them", "which", "who", "whom", "whose",
    "shall", "will", "may", "not", "no", "such", "any", "all", "said",
    "from", "into", "upon", "under", "than", "then", "also", "has", "have",
    "had", "would", "could", "should", "there", "here", "if", "but", "so",
}

_WORD_RE = re.compile(r"[a-zA-Z]{2,}")


def _term_vector(text: str) -> Counter:
    words = [
        w.lower() for w in _WORD_RE.findall(text)
        if w.lower() not in _STOPWORDS
    ]
    return Counter(words)


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    shared = set(a) & set(b)
    dot = sum(a[t] * b[t] for t in shared)
    norm_a = sum(v * v for v in a.values()) ** 0.5
    norm_b = sum(v * v for v in b.values()) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def topic_shift_score(recent_text: str, next_paragraph: str) -> float:
    """
    Returns a 0..1 score for how much of a vocabulary/topic shift occurs
    between the tail of the current chunk (`recent_text`) and the next
    candidate paragraph. 0 = same topic, 1 = completely different vocabulary.
    """
    vec_recent = _term_vector(recent_text)
    vec_next = _term_vector(next_paragraph)
    similarity = _cosine(vec_recent, vec_next)
    return 1.0 - similarity


# --------------------------------------------------------------------------- #
# Document title extraction
# --------------------------------------------------------------------------- #

_TITLE_KEYWORDS_RE = re.compile(
    r"\b(AGREEMENT|CONTRACT|DEED|LEASE|MOU|MEMORANDUM(\s+OF\s+UNDERSTANDING)?|"
    r"POLICY|NOTICE|ORDER|JUDG(E)?MENT|DECREE|PETITION|PLAINT|AFFIDAVIT|WILL|"
    r"COURT|TRIBUNAL|AGREEMENT\s+OF\s+SALE|POWER\s+OF\s+ATTORNEY|"
    r"TERMS\s+(AND|&)\s+CONDITIONS|BYLAWS?|CHARTER|CONSTITUTION)\b",
    re.IGNORECASE,
)


def _iter_raw_lines(pages: List[Dict[str, Any]], max_pages: int = 2):
    """
    Yield raw (non-paragraph-merged) lines from the first few pages.
    Titles are usually single physical lines that get merged into a larger
    paragraph block once whitespace/newlines are collapsed during cleaning,
    so title detection needs the raw per-line text.
    """
    for page in pages[:max_pages]:
        raw = page.get("text") or page.get("cleaned_text") or ""
        for line in raw.split("\n"):
            line = line.strip()
            if line:
                yield line


def extract_document_title(
    pages: List[Dict[str, Any]],
    max_pages: int = 2,
    max_lines_scanned: int = 60,
) -> Optional[str]:
    """
    Best-effort extraction of a document title from the first page(s).
    Returns None if no confident candidate is found, rather than guessing.
    """
    candidates: List[Tuple[float, str]] = []
    lines_scanned = 0

    for line in _iter_raw_lines(pages, max_pages=max_pages):
        if lines_scanned >= max_lines_scanned:
            break
        lines_scanned += 1

        if is_noise(line) or is_address_or_party_fragment(line):
            continue

        word_count = len(line.split())
        if word_count == 0 or word_count > 10:
            continue

        score = 0.0
        if line.isupper():
            score += 0.35
        if word_count <= 6:
            score += 0.15
        if _TITLE_KEYWORDS_RE.search(line):
            score += 0.55
        if re.search(r"\d", line) and not _TITLE_KEYWORDS_RE.search(line):
            score -= 0.3

        if score > 0:
            candidates.append((score, line))

    if not candidates:
        return None

    candidates.sort(key=lambda c: -c[0])
    best_score, best_line = candidates[0]
    if best_score < 0.5:
        return None

    return clean_title(best_line)


# --------------------------------------------------------------------------- #
# Word-based splitting for oversized chunks (fallback safety net)
# --------------------------------------------------------------------------- #

def chunk_by_words(
    text: str,
    max_words: int = 1200,
    overlap: int = 100,
) -> List[Dict[str, Any]]:
    """Split `text` into overlapping word-count-bounded parts."""
    words = text.split()
    chunks = []
    start = 0
    part = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunks.append({
            "text": " ".join(words[start:end]),
            "word_count": end - start,
            "part": part,
            "is_continuation": part > 0,
        })
        if end == len(words):
            return chunks
        start += max_words - overlap
        part += 1
    return chunks


# --------------------------------------------------------------------------- #
# Core chunk-building (hybrid: header + topic-shift + size-aware)
# --------------------------------------------------------------------------- #

def build_chunks(
    cleaned_document: Dict[str, Any],
    max_words: int = 1200,
    soft_target_words: int = 700,
    min_chunk_words: int = 150,
    topic_shift_threshold: float = 0.55,
    strong_topic_shift_threshold: float = 0.78,
) -> List[Dict[str, Any]]:
    """
    Build chunks using three combined signals instead of headers alone:

      1. Header signal (hard override) -- an explicit heading always starts
         a new chunk, exactly as before.
      2. Topic-shift signal -- lexical vocabulary drift between the tail of
         the current chunk and the next paragraph, used to catch section
         changes that have no explicit heading (Facts -> Arguments -> Order
         in a judgment, for example).
      3. Size pressure -- once a chunk has reached `soft_target_words`, a
         moderate topic shift is enough to close it; below that, only a
         strong topic shift (or a hard header) will close it. This keeps
         chunks from being fragmented on trivial vocabulary noise while
         still splitting proactively before `max_words` is reached, rather
         than splitting mid-sentence after the fact.

    `chunk_by_words` remains as a safety net for the rare case where no
    natural boundary is found before `max_words` is hit (e.g. a long run
    of paragraphs that are genuinely all part of one topic).
    """
    paragraphs = []
    for page in cleaned_document["pages"]:
        page_number = page["page_number"]
        for paragraph in re.split(r"\n\s*\n", page["cleaned_text"]):
            paragraph = paragraph.strip()
            if not paragraph or is_noise(paragraph):
                continue
            paragraphs.append({"text": paragraph, "page_number": page_number})

    threshold = auto_threshold([p["text"] for p in paragraphs])

    raw_chunks = []
    current_title = "Introduction"
    current_title_is_explicit = False
    current_paragraphs: List[str] = []
    current_pages: List[int] = []

    def _flush():
        """Close out the current buffer into a raw chunk, if non-empty."""
        if not current_paragraphs:
            return
        block = "\n\n".join(current_paragraphs)
        title = current_title
        if not current_title_is_explicit:
            label = auto_topic_label(block)
            if label:
                title = label
        raw_chunks.append({
            "section_title": clean_title(title),
            "text": block,
            "page_numbers": sorted(set(current_pages)),
            "word_count": len(block.split()),
        })

    for paragraph in paragraphs:
        text = paragraph["text"]
        score = header_score(text)
        current_word_count = sum(len(p.split()) for p in current_paragraphs)

        # --- Signal 1: explicit header (hard override, same as before) ---
        if score >= threshold and len(text.split()) <= 15:
            _flush()
            current_title = text
            current_title_is_explicit = True
            current_paragraphs = []
            current_pages = []
            continue

        # --- Signals 2 & 3: topic shift + size pressure ---
        if current_paragraphs and current_word_count >= min_chunk_words:
            # Compare against the tail of the current chunk (last couple of
            # paragraphs) rather than the whole chunk, so an early-chunk
            # vocabulary doesn't dilute detection of a shift happening now.
            recent_text = "\n\n".join(current_paragraphs[-2:])
            shift = topic_shift_score(recent_text, text)

            should_break = shift >= strong_topic_shift_threshold or (
                current_word_count >= soft_target_words
                and shift >= topic_shift_threshold
            )

            if should_break:
                _flush()
                current_title = "Untitled Section"
                current_title_is_explicit = False
                current_paragraphs = []
                current_pages = []

        current_paragraphs.append(text)
        current_pages.append(paragraph["page_number"])

    _flush()

    # Merge tiny fragments into the previous chunk so short trailing/leading
    # scraps don't become standalone chunks.
    merged_chunks: List[Dict[str, Any]] = []
    for chunk in raw_chunks:
        if merged_chunks and chunk["word_count"] < 30:
            previous = merged_chunks[-1]
            previous["text"] += "\n\n" + chunk["text"]
            previous["word_count"] += chunk["word_count"]
            previous["page_numbers"] = sorted(
                set(previous["page_numbers"] + chunk["page_numbers"])
            )
        else:
            merged_chunks.append(chunk)

    final_chunks = []
    chunk_index = 0
    for chunk in merged_chunks:
        if chunk["word_count"] <= max_words:
            final_chunks.append({
                "chunk_id": str(chunk_index),
                "chunk_index": chunk_index,
                "section_title": chunk["section_title"],
                "page_numbers": chunk["page_numbers"],
                "text": chunk["text"],
                "word_count": chunk["word_count"],
                "is_continuation": False,
            })
            chunk_index += 1
        else:
            # Safety net -- should be rare now that breaks happen proactively.
            parts = chunk_by_words(chunk["text"], max_words=max_words)
            for part in parts:
                final_chunks.append({
                    "chunk_id": str(chunk_index),
                    "chunk_index": chunk_index,
                    "section_title": chunk["section_title"],
                    "page_numbers": chunk["page_numbers"],
                    "text": part["text"],
                    "word_count": part["word_count"],
                    "is_continuation": part["is_continuation"],
                })
                chunk_index += 1

    return final_chunks


def chunk_document(
    cleaned_document: Dict[str, Any],
    max_words: int = 1200,
    soft_target_words: int = 700,
    min_chunk_words: int = 150,
    topic_shift_threshold: float = 0.55,
    strong_topic_shift_threshold: float = 0.78,
    verbose: bool = False,
) -> Dict[str, Any]:
    """
    Public entry point. Returns the chunked_document dict with an added
    top-level `document_title` field (best-effort, may be None), separate
    from any chunk's `section_title`.
    """
    document_title = extract_document_title(cleaned_document["pages"])

    chunks = build_chunks(
        cleaned_document=cleaned_document,
        max_words=max_words,
        soft_target_words=soft_target_words,
        min_chunk_words=min_chunk_words,
        topic_shift_threshold=topic_shift_threshold,
        strong_topic_shift_threshold=strong_topic_shift_threshold,
    )

    chunked_document = {
        "file_name": cleaned_document["file_name"],
        "file_type": cleaned_document["file_type"],
        "document_title": document_title,
        "total_pages": cleaned_document["total_pages"],
        "pages": cleaned_document["pages"],
        "statistics": cleaned_document["statistics"],
        "chunks": chunks,
    }

    if verbose:
        print("\n========== CHUNK SUMMARY ==========\n")
        print(f"Document Title : {document_title!r}")
        print(f"Total Chunks   : {len(chunks)}")
        print(f"Total Pages    : {chunked_document['total_pages']}")
        print()
        for chunk in chunks:
            print(
                f"[{chunk['chunk_id']}] "
                f"{chunk['section_title']} | "
                f"{chunk['word_count']} words | "
                f"Pages {chunk['page_numbers']} | "
                f"Continuation={chunk['is_continuation']}"
            )
            print("-" * 70)

    return chunked_document