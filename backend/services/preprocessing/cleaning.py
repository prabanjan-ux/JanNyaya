import re
import unicodedata

def normalize_unicode(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    replacements = {
        "\ufb00": "ff",
        "\ufb01": "fi",
        "\ufb02": "fl",
        "\ufb03": "ffi",
        "\ufb04": "ffl",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": " - ",
        "\u00A0": " ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def remove_invisible_characters(text: str) -> str:
    invisible = [
        "\u200b",
        "\u200c",
        "\u200d",
        "\ufeff",
        "\u2060",
        "\u00ad",
    ]
    for ch in invisible:
        text = text.replace(ch, "")
    return text

def normalize_whitespace(text: str) -> str:
    text = text.replace("\t", " ")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [
        line.rstrip()
        for line in text.split("\n")
    ]
    return "\n".join(lines).strip()

def repair_hyphenated_words(text: str) -> str:
    return re.sub(
        r"([A-Za-z])-\n([A-Za-z])",
        r"\1\2",
        text,
    )

def repair_wrapped_lines(text: str) -> str:
    lines = text.split("\n")
    repaired = []
    i = 0
    while i < len(lines):
        current = lines[i].rstrip()
        if not current:
            repaired.append("")
            i += 1
            continue
        while (
            i + 1 < len(lines)
            and lines[i + 1].strip()
            and not current.endswith(
                (
                    ".",
                    "!",
                    "?",
                    ";",
                    ":",
                )
            )
            and not re.match(
                r"^([A-Z0-9 .()/-]{3,})$",
                lines[i + 1].strip()
            )
        ):
            current += " " + lines[i + 1].strip()
            i += 1
        repaired.append(current)
        i += 1
    return "\n".join(repaired)

def remove_page_artifacts(text: str) -> str:
    patterns = [
        r"^\s*Page\s+\d+\s*$",
        r"^\s*Page\s+\d+\s+of\s+\d+\s*$",
        r"^\s*-\s*\d+\s*-\s*$",
        r"^\s*Downloaded.*$",
        r"^\s*Confidential\s*$",
        r"^\s*Draft\s*$",
        r"^\s*\d+\s*$",
    ]
    for pattern in patterns:
        text = re.sub(
            pattern,
            "",
            text,
            flags=re.MULTILINE | re.IGNORECASE,
        )
    return text

def remove_ocr_noise(text: str) -> str:
    cleaned = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            cleaned.append("")
            continue
        if re.fullmatch(r"[^\w]{4,}",stripped,):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)

def remove_duplicate_lines(text: str) -> str:
    cleaned = []
    previous = None
    for line in text.splitlines():
        current = line.strip()
        if current and current == previous:
            continue
        cleaned.append(line)
        previous = current
    return "\n".join(cleaned)

def fix_common_ocr_errors(text: str) -> str:
    corrections = {
        r"\b1aw\b": "law",
        r"\b1egal\b": "legal",
        r"\b1iability\b": "liability",
        r"\b1ien\b": "lien",
        r"\bshal1\b": "shall",
        r"\bwil1\b": "will",
        r"\bgovemment\b": "government",
        r"\bjudgement\b": "judgment",
    }
    for pattern, replacement in corrections.items():
        text = re.sub(
            pattern,
            replacement,
            text,
            flags=re.IGNORECASE,
        )
    return text

def common_cleaning(text: str) -> str:
    text = normalize_unicode(text)
    text = remove_invisible_characters(text)
    text = normalize_whitespace(text)
    text = repair_hyphenated_words(text)
    text = repair_wrapped_lines(text)
    text = remove_page_artifacts(text)
    text = remove_duplicate_lines(text)
    return text

def ocr_cleaning(text: str) -> str:
    text = remove_ocr_noise(text)
    text = fix_common_ocr_errors(text)
    return text


def collect_statistics(document):
    total_words = 0
    total_characters = 0
    total_lines = 0
    ocr_pages = 0
    clean_pages = 0
    for page in document["pages"]:
        text = page["cleaned_text"]
        total_words += len(text.split())
        total_characters += len(text)
        total_lines += len(text.splitlines())
        if page["ocr_used"]:
            ocr_pages += 1
        else:
            clean_pages += 1
    return {
        "total_pages": len(document["pages"]),
        "ocr_pages": ocr_pages,
        "clean_pages": clean_pages,
        "total_words": total_words,
        "total_characters": total_characters,
        "total_lines": total_lines
    }


def clean_document(document: dict):
    cleaned_pages = []
    for page in document["pages"]:
        original_text = page["text"]
        cleaned_text = common_cleaning(original_text)
        if page["ocr_used"]:
            cleaned_text = ocr_cleaning(cleaned_text)
        cleaned_pages.append({
            "page_number": page["page_number"],
            "text": original_text,
            "cleaned_text": cleaned_text,
            "ocr_used": page["ocr_used"]
        })
    cleaned_document = {
        "file_name": document["file_name"],
        "file_type": document["file_type"],
        "total_pages": document["total_pages"],
        "pages": cleaned_pages
    }
    cleaned_document["statistics"] = collect_statistics(
        cleaned_document
    )
    return cleaned_document