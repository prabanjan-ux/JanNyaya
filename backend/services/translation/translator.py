from deep_translator import GoogleTranslator
import time

# ============================================================
# SUPPORTED LANGUAGES
# ============================================================

LANGUAGES = {
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam"
}

MAX_CHARS = 4900
MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds


# ============================================================
# SPLIT LARGE TEXT INTO SAFE CHUNKS
# ============================================================

def split_text(text: str, max_chars: int = MAX_CHARS):
    """
    Splits text into chunks close to max_chars.
    Prefers splitting at paragraph or sentence boundaries.
    """

    if not text:
        return []

    if len(text) <= max_chars:
        return [text]

    chunks = []
    remaining = text

    while len(remaining) > max_chars:

        split_at = remaining.rfind("\n", 0, max_chars)

        if split_at == -1:
            split_at = remaining.rfind(". ", 0, max_chars)

        if split_at == -1:
            split_at = remaining.rfind(" ", 0, max_chars)

        if split_at == -1:
            split_at = max_chars

        chunks.append(remaining[:split_at].strip())
        remaining = remaining[split_at:].strip()

    if remaining:
        chunks.append(remaining)

    return chunks


# ============================================================
# TRANSLATE SINGLE CHUNK
# ============================================================

def _translate_chunk(chunk, source, target):
    """
    Translate one chunk with retry mechanism.
    """

    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            return GoogleTranslator(
                source=source,
                target=target
            ).translate(chunk)

        except Exception as e:
            last_error = e

            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)

    raise Exception(str(last_error))


# ============================================================
# TRANSLATE COMPLETE TEXT
# ============================================================

def translate_text(
    text: str,
    target_language: str,
    source_language: str = "en"
):
    """
    Translate complete text into a target language.
    Automatically handles large documents.

    Returns:
    {
        success: bool,
        translation: str | None,
        error: str | None
    }
    """

    if target_language not in LANGUAGES:
        return {
            "success": False,
            "translation": None,
            "error": f"Unsupported language: {target_language}"
        }

    try:

        chunks = split_text(text)

        translated_chunks = []

        for chunk in chunks:
            translated = _translate_chunk(
                chunk,
                source_language,
                target_language
            )
            translated_chunks.append(translated)

        return {
            "success": True,
            "translation": "\n".join(translated_chunks),
            "error": None
        }

    except Exception as e:

        return {
            "success": False,
            "translation": None,
            "error": str(e)
        }


# ============================================================
# TRANSLATE TO ALL LANGUAGES
# ============================================================

def translate_to_all_languages(
    text: str,
    source_language: str = "en"
):
    """
    Translate text into all supported languages.

    Returns:
    {
        "hi": {...},
        "ta": {...},
        ...
    }
    """

    results = {}

    for lang_code in LANGUAGES:

        results[lang_code] = translate_text(
            text=text,
            target_language=lang_code,
            source_language=source_language
        )

    return results


# ============================================================
# UI HELPER
# ============================================================

def translate_text_single(text: str,language_name: str):

    reverse_map = {
        name: code
        for code, name in LANGUAGES.items()
    }

    lang_code = reverse_map.get(language_name)

    if not lang_code:
        raise ValueError(f"Unsupported language: {language_name}")

    result = translate_text(text, lang_code)

    if not result["success"]:
        raise Exception(result["error"])

    return result["translation"]