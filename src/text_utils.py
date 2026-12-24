
import unicodedata


def clean_text(text: str) -> str:
    """
    Remove whitespace at the beginning and end of a string.
    """
    return text.strip()


def category_key(category: str) -> str:
    """
    Normalize a category for case-insensitive comparison.

    Steps:
    1. Remove leading and trailing whitespace.
    2. Normalize Unicode using NFC.
    3. Convert to lowercase using casefold().
    """
    normalized = unicodedata.normalize(
        "NFC",
        category.strip()
    )

    return normalized.casefold()
