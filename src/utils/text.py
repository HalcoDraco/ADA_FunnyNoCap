"""Caption text helpers."""

import re
import unicodedata

_NON_WORD = re.compile(r"[^\w\s']")
_SPACES = re.compile(r"\s+")


def normalize_caption(text):
    """Lower-case, unify quotes, drop punctuation and collapse spaces (for duplicate checks)."""
    text = unicodedata.normalize("NFKC", str(text)).lower().replace("’", "'").replace("‘", "'")
    return _SPACES.sub(" ", _NON_WORD.sub(" ", text)).strip()


def has_text(text):
    """True if the caption contains at least one letter or digit."""
    return isinstance(text, str) and any(ch.isalnum() for ch in text)


def n_words(text):
    """Number of whitespace-separated words of the normalised caption."""
    return len(normalize_caption(text).split())
