import re
from typing import Optional, List, Dict, Any

from lingua import Language, LanguageDetectorBuilder

import spacy

import yake


language_detector = (
    LanguageDetectorBuilder
    .from_all_languages()
    .build()
)


def detect_language(text: str) -> str:
    if not text.strip():
        return "unknown"
    language = language_detector.detect_language_of(text)
    if language is None:
        return "unknown"
    return language.iso_code_639_1.name.lower()


def extract_defined_terms(text: str):
    patterns = [
        r'"([^"]+)"\s+means',
        r'"([^"]+)"\s+shall\s+mean',
        r'"([^"]+)"\s+refers\s+to',
        r"'([^']+)'\s+means",
        r"'([^']+)'\s+shall\s+mean",
    ]
    terms = set()
    for pattern in patterns:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        for match in matches:
            match = match.strip()
            if match:
                terms.add(match)
    return sorted(terms)


def extract_citations(text: str):
    patterns = [
        r"Section\s+\d+[A-Za-z0-9()/-]*",
        r"Article\s+\d+[A-Za-z0-9()/-]*",
        r"Clause\s+\d+[A-Za-z0-9()/-]*",
        r"Rule\s+\d+[A-Za-z0-9()/-]*",
        r"Order\s+[A-Za-z0-9()/-]+",
        r"Schedule\s+[A-Za-z0-9()/-]+",
        r"Appendix\s+[A-Za-z0-9()/-]+",
    ]
    citations = set()
    for pattern in patterns:
        for match in re.findall(pattern, text, flags=re.IGNORECASE):
            citations.add(match.strip())
    return sorted(citations)


def extract_references(text: str):
    # NOTE: the original version of this function concatenated two pattern
    # strings without a separating comma, which silently merged them into
    # one broken regex that could never match ("Refer to Section...Refer to
    # Clause..." as a single literal sequence). Fixed here.
    patterns = [
        r"See\s+Section\s+\d+[A-Za-z0-9()/-]*",
        r"See\s+Clause\s+\d+[A-Za-z0-9()/-]*",
        r"Refer\s+to\s+Section\s+\d+[A-Za-z0-9()/-]*",
        r"Refer\s+to\s+Clause\s+\d+[A-Za-z0-9()/-]*",
        r"As\s+provided\s+in\s+Section\s+\d+[A-Za-z0-9()/-]*",
        r"Subject\s+to\s+Clause\s+\d+[A-Za-z0-9()/-]*",
    ]
    references = set()
    for pattern in patterns:
        for match in re.findall(pattern, text, flags=re.IGNORECASE):
            references.add(match.strip())
    return sorted(references)


# Load Models
nlp = spacy.load("en_core_web_sm")

keyword_extractor = yake.KeywordExtractor(
    lan="en",
    n=3,
    dedupLim=0.9,
    dedupFunc="seqm",
    windowsSize=2,
    top=15,  # pull a few extra so blacklist filtering still leaves top_k
)


# --------------------------------------------------------------------------- #
# Named Entity Recognition + legal role classification
# --------------------------------------------------------------------------- #

_ALLOWED_ENTITY_LABELS = {
    "PERSON", "ORG", "GPE", "LOC", "LAW", "DATE", "MONEY", "PERCENT",
    "PRODUCT", "EVENT",
}

# Context words looked for in a window around an entity mention to infer
# its legal role. This is deliberately shallow (regex over a text window,
# not coreference resolution) -- it catches the common "Mr. X, the
# petitioner, submitted..." pattern without needing a model.
_ROLE_CONTEXT_PATTERNS: List[tuple] = [
    ("Petitioner", [r"\bpetitioner\b", r"\bappellant\b", r"\bcomplainant\b", r"\bplaintiff\b"]),
    ("Respondent", [r"\brespondent\b", r"\bdefendant\b", r"\baccused\b"]),
    ("Judge", [r"\bhon'?ble\b", r"\bjustice\b", r"\bpresiding officer\b", r"\bmagistrate\b"]),
    ("Witness", [r"\bpw[-\s]?\d*\b", r"\bdw[-\s]?\d*\b", r"\bwitness\b", r"\bdeponent\b"]),
    ("Court/Tribunal", [r"\bcourt\b", r"\btribunal\b", r"\bcommission\b", r"\bbench\b"]),
    ("Employer", [r"\bemployer\b"]),
    ("Employee", [r"\bemployee\b"]),
    ("Landlord", [r"\blandlord\b", r"\blessor\b"]),
    ("Tenant", [r"\btenant\b", r"\blessee\b"]),
    ("Police Authority", [r"\bpolice station\b", r"\binspector\b", r"\bs\.?h\.?o\.?\b", r"\binvestigating officer\b"]),
    ("Regulator/Authority", [r"\bauthority\b", r"\bregulator\b", r"\bcommissioner\b"]),
]
_ROLE_PATTERNS_COMPILED = [
    (role, [re.compile(p, re.IGNORECASE) for p in patterns])
    for role, patterns in _ROLE_CONTEXT_PATTERNS
]

_ROLE_ELIGIBLE_LABELS = {"PERSON", "ORG", "GPE"}
_ROLE_WINDOW_CHARS = 70


def _first_role_match(segment: str) -> Optional[str]:
    """Returns the role whose pattern matches earliest in `segment`, or None."""
    best_role = None
    best_pos = None
    for role, patterns in _ROLE_PATTERNS_COMPILED:
        for p in patterns:
            m = p.search(segment)
            if m and (best_pos is None or m.start() < best_pos):
                best_pos = m.start()
                best_role = role
    return best_role


# Entities whose own text already names their institutional role -- no
# context needed, and context is actively unreliable here since "the
# Hon'ble Court" often sits in the same sentence as other parties' role
# words (accused, petitioner, etc.) that a window scan would wrongly latch
# onto instead.
_SELF_TEXT_ROLE_RULES = [
    ("ORG", re.compile(r"\b(court|tribunal|commission|bench)\b", re.IGNORECASE), "Court/Tribunal"),
    ("ORG", re.compile(r"\bpolice station\b", re.IGNORECASE), "Police Authority"),
    ("PERSON", re.compile(r"\b(hon'?ble|justice)\b", re.IGNORECASE), "Judge"),
]

_APPOSITION_MAX_GAP = 60  # max chars between the two commas bounding a role phrase


def _infer_entity_role(entity_text: str, label: str, full_text: str) -> Optional[str]:
    if label not in _ROLE_ELIGIBLE_LABELS:
        return None

    # Pass 0: self-referential entity text (e.g. "the Hon'ble Court" is
    # obviously the court -- don't second-guess it with nearby context).
    for expected_label, pattern, role in _SELF_TEXT_ROLE_RULES:
        if label == expected_label and pattern.search(entity_text):
            return role

    idx = full_text.find(entity_text)
    if idx == -1:
        return None
    entity_end = idx + len(entity_text)

    # Pass 1: strict right apposition -- "Priya Sharma, the tenant," --
    # the role phrase must sit directly between two commas immediately
    # after the entity. This is deliberately strict (not "somewhere in
    # the next N characters") so it doesn't pick up an unrelated role
    # word later in the same sentence.
    comma1 = full_text.find(",", entity_end)
    if comma1 != -1 and comma1 - entity_end <= 2:
        comma2 = full_text.find(",", comma1 + 1)
        if comma2 != -1 and comma2 - comma1 <= _APPOSITION_MAX_GAP:
            role = _first_role_match(full_text[comma1 + 1:comma2])
            if role:
                return role

    # Pass 2: strict left apposition -- "the landlord, Rajesh Kumar,".
    comma_before_entity = full_text.rfind(",", 0, idx)
    if comma_before_entity != -1 and idx - comma_before_entity <= 2:
        comma_before_that = full_text.rfind(",", 0, comma_before_entity)
        if comma_before_that != -1 and comma_before_entity - comma_before_that <= _APPOSITION_MAX_GAP:
            role = _first_role_match(full_text[comma_before_that + 1:comma_before_entity])
            if role:
                return role

    # Pass 3: fall back to a wider window scan for non-apposition cues
    # (e.g. "PW-1, Mr. Anil Verma, testified..." where the role marker is
    # a couple of words further back than strict apposition allows).
    start = max(0, idx - _ROLE_WINDOW_CHARS)
    end = min(len(full_text), entity_end + _ROLE_WINDOW_CHARS)
    window = full_text[start:end]
    return _first_role_match(window)


def extract_entities(text: str):
    doc = nlp(text)
    entities = []
    seen = set()

    for ent in doc.ents:
        if ent.label_ not in _ALLOWED_ENTITY_LABELS:
            continue
        key = (ent.text, ent.label_)
        if key in seen:
            continue
        seen.add(key)
        role = _infer_entity_role(ent.text, ent.label_, text)
        entity_record = {"text": ent.text, "label": ent.label_}
        if role:
            entity_record["role"] = role
        entities.append(entity_record)
    return entities


# --------------------------------------------------------------------------- #
# Keyword extraction (YAKE + legal-aware filtering)
# --------------------------------------------------------------------------- #

# Generic contract boilerplate that YAKE tends to surface because it's
# statistically distinctive within a chunk despite carrying no legal
# meaning on its own. Filtered out after extraction.
_KEYWORD_BLACKLIST = {
    "the agreement", "this agreement", "shall be", "party", "parties",
    "thereof", "herein", "hereunder", "hereby", "such", "said agreement",
    "the party", "the parties", "aforesaid", "hereinafter", "shall not",
}

# Domain-specific legal vocabulary. If one of these phrases appears
# verbatim in the chunk but YAKE didn't surface it, it's injected directly
# -- these terms are almost always more useful for retrieval than
# statistically "distinctive" but legally meaningless YAKE output.
_LEGAL_KEYWORD_BOOST_TERMS = [
    "confidentiality", "force majeure", "indemnity", "indemnification",
    "governing law", "dispute resolution", "arbitration", "termination",
    "liquidated damages", "limitation of liability", "warranties",
    "representations", "severability", "assignment", "non-disclosure",
    "jurisdiction", "consideration", "breach of contract",
]


def extract_keywords(text: str, top_k: int = 10):
    if not text.strip():
        return []

    raw_keywords = keyword_extractor.extract_keywords(text)
    filtered = [
        (kw, score) for kw, score in raw_keywords
        if kw.lower().strip() not in _KEYWORD_BLACKLIST
    ]

    existing_lower = {kw.lower() for kw, _ in filtered}
    lower_text = text.lower()
    for term in _LEGAL_KEYWORD_BOOST_TERMS:
        if term in lower_text and term not in existing_lower:
            # Synthetic score of 0.0 places boosted legal terms ahead of
            # YAKE results, since YAKE scores are lower-is-better.
            filtered.append((term, 0.0))
            existing_lower.add(term)

    filtered.sort(key=lambda item: item[1])

    results = []
    for keyword, score in filtered[:top_k]:
        results.append({"keyword": keyword, "score": round(float(score), 4)})
    return results


# --------------------------------------------------------------------------- #
# Document type inference (lightweight, used to bias section-type scoring)
# --------------------------------------------------------------------------- #

_LITIGATION_DOC_TYPES = {
    "judgment", "judgement", "order", "petition", "plaint", "affidavit",
    "decree", "fir",
}
_CONTRACT_DOC_TYPES = {
    "agreement", "contract", "deed", "lease", "mou", "memorandum",
    "policy", "will", "power of attorney", "terms and conditions",
    "bylaws", "charter",
}

_DOC_TYPE_RE = re.compile(
    r"\b(AGREEMENT|CONTRACT|DEED|LEASE|MOU|MEMORANDUM|POLICY|NOTICE|ORDER|"
    r"JUDG(E)?MENT|DECREE|PETITION|PLAINT|AFFIDAVIT|WILL|FIR|"
    r"POWER\s+OF\s+ATTORNEY|TERMS\s+(AND|&)\s+CONDITIONS|BYLAWS?|CHARTER)\b",
    re.IGNORECASE,
)


def infer_document_type(document_title: Optional[str], sample_text: str = "") -> str:
    """
    Best-effort, deterministic guess at the document type, used only to
    bias section-type classification (litigation vocabulary vs. contract
    vocabulary). This is intentionally shallow -- if the pipeline already
    computes a real `document_type` upstream, pass that in to
    `enrich_document` instead and this function won't be called.
    """
    haystack = document_title or ""
    if not haystack:
        haystack = sample_text[:500]
    match = _DOC_TYPE_RE.search(haystack)
    if not match:
        return "unknown"
    return match.group(0).lower()


def _document_type_bias(document_type: Optional[str]) -> Optional[str]:
    """Returns 'litigation', 'contract', or None (no bias) for a doc type string."""
    if not document_type:
        return None
    dt = document_type.lower()
    if any(term in dt for term in _LITIGATION_DOC_TYPES):
        return "litigation"
    if any(term in dt for term in _CONTRACT_DOC_TYPES):
        return "contract"
    return None


# --------------------------------------------------------------------------- #
# Section-type classification
# --------------------------------------------------------------------------- #

_CONTRACT_SECTION_TYPES: Dict[str, List[str]] = {
    "Definitions": ["definitions", "shall mean", "interpretation of terms"],
    "Parties": ["parties to this agreement", "party of the first part", "party of the second part"],
    "Payment": ["payment", "fees", "consideration", "invoice", "remuneration"],
    "Termination": ["termination", "terminate this agreement", "notice of termination"],
    "Confidentiality": ["confidentiality", "confidential information", "non-disclosure"],
    "Liability": ["liability", "limitation of liability", "consequential damages"],
    "Indemnity": ["indemnity", "indemnification", "indemnify and hold harmless"],
    "Warranty": ["warranty", "warranties", "representations and warranties"],
    "Governing Law": ["governing law", "laws of india", "courts of"],
    "Dispute Resolution": ["dispute resolution", "arbitration", "mediation"],
    "Force Majeure": ["force majeure", "act of god"],
    "Assignment": ["assignment", "assign this agreement"],
    "Miscellaneous": ["entire agreement", "severability", "counterparts", "waiver", "amendment"],
    "Schedule/Annexure": ["schedule", "annexure", "appendix", "exhibit"],
}

_LITIGATION_SECTION_TYPES: Dict[str, List[str]] = {
    "Preamble/Recitals": ["whereas", "recitals", "preamble"],
    "Facts": ["facts of the case", "brief facts", "background of the case"],
    "Evidence": ["evidence", "witness", "cross-examination", "deposition"],
    "Arguments": ["arguments", "submissions", "counsel argued", "contended"],
    "Grounds": ["grounds", "grounds of appeal", "grounds for relief"],
    "Prayer": ["prayer", "relief sought", "prays that"],
    "Findings/Reasoning": ["findings", "reasoning", "court observed", "in our view", "analysis"],
    "Order/Judgment": ["hereby directs", "appeal is dismissed", "appeal is allowed", "is hereby held", "order of the court"],
    "Notices": ["notice is hereby given", "take notice"],
}

_ALL_SECTION_TYPES: Dict[str, List[str]] = {**_CONTRACT_SECTION_TYPES, **_LITIGATION_SECTION_TYPES}
_SECTION_TYPE_ORIGIN: Dict[str, str] = {
    **{k: "contract" for k in _CONTRACT_SECTION_TYPES},
    **{k: "litigation" for k in _LITIGATION_SECTION_TYPES},
}

_BIAS_MULTIPLIER = 1.15


def classify_section_type(
    section_title: str,
    text: str,
    document_type: Optional[str] = None,
) -> str:
    """
    Classifies a chunk into a section type using two passes:
      1. Title match (high confidence) -- if the chunk's own section_title
         directly names a known section type, use it immediately.
      2. Body keyword scoring -- otherwise score the chunk text against
         every section type's keyword list, optionally biased toward
         contract or litigation vocabulary based on `document_type`.

    Returns "General" if nothing scores above a minimum confidence floor,
    rather than forcing a guess.
    """
    title_lower = (section_title or "").lower()
    for section_type, keywords in _ALL_SECTION_TYPES.items():
        if any(keyword in title_lower for keyword in keywords):
            return section_type

    bias = _document_type_bias(document_type)
    lower_text = text.lower()

    best_type = "General"
    best_score = 0.0
    for section_type, keywords in _ALL_SECTION_TYPES.items():
        score = sum(lower_text.count(keyword) for keyword in keywords)
        if score == 0:
            continue
        if bias and _SECTION_TYPE_ORIGIN[section_type] == bias:
            score *= _BIAS_MULTIPLIER
        if score > best_score:
            best_score = score
            best_type = section_type

    # Require at least a couple of keyword hits before trusting the
    # classification -- a single incidental mention shouldn't relabel
    # a whole chunk.
    if best_score < 1.5:
        return "General"
    return best_type


# --------------------------------------------------------------------------- #
# Legal domain classification
# --------------------------------------------------------------------------- #

_LEGAL_DOMAINS: Dict[str, List[str]] = {
    "Employment": ["employee", "employer", "salary", "probation", "resignation", "notice period", "workplace"],
    "Property/Real Estate": ["lease", "tenant", "landlord", "premises", "rent", "sale deed", "possession", "vacate"],
    "Consumer Protection": ["consumer", "deficiency of service", "unfair trade practice", "consumer forum"],
    "Criminal": ["accused", "fir", "police station", "offence", "bail", "prosecution", "ipc"],
    "Family": ["divorce", "custody", "maintenance", "marriage", "alimony", "matrimonial"],
    "Corporate": ["shareholder", "board of directors", "incorporation", "memorandum of association", "articles of association"],
    "Intellectual Property": ["trademark", "copyright", "patent", "infringement", "intellectual property"],
    "Banking/Finance": ["loan", "mortgage", "interest rate", "default", "recovery", "nbfc"],
    "Tax": ["income tax", "gst", "assessment year", "taxable", "tax authority"],
    "Civil Litigation": ["plaintiff", "defendant", "suit", "decree", "civil procedure", "injunction"],
    "Constitutional": ["fundamental rights", "constitution", "writ petition", "article 226", "article 32"],
}


def classify_legal_domain(text: str) -> str:
    """
    Deterministic keyword-based domain classification. Returns "General"
    if no domain scores meaningfully -- most individual chunks (e.g. a
    Definitions or Miscellaneous section) genuinely won't carry strong
    domain signal, and that's fine; the document-level aggregate in
    `enrich_document` is usually the more useful signal for retrieval.
    """
    lower_text = text.lower()
    best_domain = "General"
    best_score = 0
    for domain, keywords in _LEGAL_DOMAINS.items():
        score = sum(lower_text.count(keyword) for keyword in keywords)
        if score > best_score:
            best_score = score
            best_domain = domain
    if best_score < 2:
        return "General"
    return best_domain


# --------------------------------------------------------------------------- #
# Importance scoring
# --------------------------------------------------------------------------- #

_SECTION_TYPE_IMPORTANCE: Dict[str, float] = {
    "Definitions": 0.30,
    "Parties": 0.40,
    "Payment": 0.75,
    "Termination": 0.90,
    "Confidentiality": 0.80,
    "Liability": 0.85,
    "Indemnity": 0.85,
    "Warranty": 0.70,
    "Governing Law": 0.60,
    "Dispute Resolution": 0.75,
    "Force Majeure": 0.50,
    "Assignment": 0.50,
    "Miscellaneous": 0.35,
    "Schedule/Annexure": 0.40,
    "Preamble/Recitals": 0.30,
    "Facts": 0.70,
    "Evidence": 0.65,
    "Arguments": 0.75,
    "Grounds": 0.75,
    "Prayer": 0.80,
    "Findings/Reasoning": 0.90,
    "Order/Judgment": 0.95,
    "Notices": 0.50,
    "General": 0.50,
}


def compute_importance(
    section_type: str,
    citations: List[str],
    defined_terms: List[str],
    entities: List[dict],
    word_count: int,
) -> float:
    """
    Deterministic importance score in [0, 1]. Starts from a base score
    tied to section type (a Termination clause matters more than
    Miscellaneous boilerplate by default), then nudges up for chunks
    that are substantively dense -- citations, defined terms, and named
    entities all suggest operative legal content rather than filler.
    Very short chunks (likely merged fragments) are nudged down slightly.
    """
    base = _SECTION_TYPE_IMPORTANCE.get(section_type, 0.5)

    density_bonus = 0.0
    density_bonus += min(len(citations) * 0.02, 0.08)
    density_bonus += min(len(defined_terms) * 0.02, 0.06)
    density_bonus += min(len(entities) * 0.01, 0.06)

    length_penalty = 0.05 if word_count < 40 else 0.0

    score = base + density_bonus - length_penalty
    return round(max(0.0, min(1.0, score)), 3)


# --------------------------------------------------------------------------- #
# Enrich one chunk
# --------------------------------------------------------------------------- #

def enrich_chunk(chunk: dict, document_type: Optional[str] = None):
    text = chunk["text"]
    section_title = chunk.get("section_title", "")

    language = detect_language(text)
    if language == "en":
        keywords = extract_keywords(text)
        entities = extract_entities(text)
    else:
        keywords = []
        entities = []

    defined_terms = extract_defined_terms(text)
    citations = extract_citations(text)
    references = extract_references(text)

    section_type = classify_section_type(section_title, text, document_type)
    legal_domain = classify_legal_domain(text)
    importance = compute_importance(
        section_type=section_type,
        citations=citations,
        defined_terms=defined_terms,
        entities=entities,
        word_count=chunk.get("word_count", len(text.split())),
    )

    metadata = {
        "language": language,
        "section_type": section_type,
        "legal_domain": legal_domain,
        "keywords": keywords,
        "entities": entities,
        "defined_terms": defined_terms,
        "citations": citations,
        "references": references,
        "importance": importance,
    }
    enriched_chunk = chunk.copy()
    enriched_chunk["metadata"] = metadata
    return enriched_chunk


# --------------------------------------------------------------------------- #
# Enrich complete document
# --------------------------------------------------------------------------- #

def enrich_document(
    chunked_document: dict,
    document_type: Optional[str] = None,
    verbose: bool = False,
):
    """
    `document_type` is optional. If the pipeline already computes a real
    document type upstream (mentioned in the enrichment review as an
    existing but unused signal), pass it in here so section-type
    classification can be biased toward contract vs. litigation
    vocabulary. If omitted, a lightweight fallback guess is made from
    `document_title`.
    """
    if document_type is None:
        sample_text = ""
        if chunked_document.get("chunks"):
            sample_text = chunked_document["chunks"][0].get("text", "")
        document_type = infer_document_type(
            chunked_document.get("document_title"), sample_text
        )

    enriched_chunks = []
    total_chunks = len(chunked_document["chunks"])

    if verbose:
        print("\n========== CHUNK ENRICHMENT ==========\n")
        print(f"Document type (inferred/provided): {document_type!r}")
        print(f"Processing {total_chunks} chunks...\n")

    domain_votes: Dict[str, int] = {}
    for chunk in chunked_document["chunks"]:
        enriched_chunk = enrich_chunk(chunk, document_type=document_type)
        enriched_chunks.append(enriched_chunk)

        domain = enriched_chunk["metadata"]["legal_domain"]
        if domain != "General":
            domain_votes[domain] = domain_votes.get(domain, 0) + 1

        if verbose:
            meta = enriched_chunk["metadata"]
            print(
                f"[{chunk['chunk_id']}] {chunk['section_title']} "
                f"-> {meta['section_type']} | "
                f"importance={meta['importance']} | "
                f"domain={meta['legal_domain']} ✓"
            )

    document_legal_domain = max(domain_votes, key=domain_votes.get) if domain_votes else "General"

    enriched_document = {
        "file_name": chunked_document["file_name"],
        "file_type": chunked_document["file_type"],
        "total_pages": chunked_document["total_pages"],
        "pages": chunked_document["pages"],
        "statistics": chunked_document["statistics"],
        "document_type": document_type,
        "legal_domain": document_legal_domain,
        "chunks": enriched_chunks,
    }

    if verbose:
        print("\n========== SUMMARY ==========\n")
        print(f"Chunks Enriched      : {len(enriched_chunks)}")
        print(f"Pages                : {enriched_document['total_pages']}")
        print(f"Document Legal Domain: {document_legal_domain}")

    return enriched_document