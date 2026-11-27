"""Compares an agent's answer with the expected one."""
import hashlib
import re
import unicodedata

ITERATIONS = 200_000


def _number(text):
    cleaned = re.sub(r"(?i)\btnd\b|\bdt\b|%", "", text).strip().rstrip(".")
    # Commas are only accepted as thousands separators: 1,234.50
    if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?", cleaned):
        cleaned = cleaned.replace(",", "")
    if re.fullmatch(r"[+-]?(\d+(\.\d+)?|\.\d+)", cleaned):
        value = round(float(cleaned), 2)
        return f"{value + 0:.2f}"
    return None


def _text(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text).strip().strip(" .!\"'`*").casefold()
    return re.sub(r"^v(?=\d+\.\d+)", "", text)  # v2.1.0 and 2.1.0 are the same


def normalize(answer):
    """Ignores capitals, extra spaces, final punctuation and number formatting."""
    answer = str(answer).strip().strip("\"'`*").strip()
    number = _number(answer)
    if number is not None:
        return number
    parts = [p.strip() for p in re.split(r"[,;]", answer) if p.strip()]
    return "|".join(_number(p) or _text(p) for p in parts)


def digest(normalized, salt, iterations=ITERATIONS):
    return hashlib.pbkdf2_hmac("sha256", normalized.encode(), salt.encode(), iterations).hex()
