"""
numbers.py — locale-aware number parsing.

Official documents around the world disagree on how to write numbers:

    Turkish / most of Europe : 12.345,67   (dot = thousands, comma = decimal)
    US / UK                  : 12,345.67   (comma = thousands, dot = decimal)

Mis-reading "1.234" as 1.234 instead of 1234 (or vice-versa) is one of the most
dangerous errors a document assistant can make on a tax or bank statement, so
parsing is deliberately explicit and auditable here.

Derived and generalised from the dense-table number parser the author built for
the Sentient Arena (OfficeQA) challenge; that version assumed US formatting,
this one auto-detects.
"""

from __future__ import annotations

import re

# Values that mean "no data" — must NEVER be silently treated as zero.
_NULLISH = {"", "—", "--", "-", "–", "n.a.", "na", "n/a", "yok", "...", "…", "///", "*"}

# Currency / unit noise stripped before parsing.
_CURRENCY = ["₺", "tl", "try", "$", "usd", "€", "eur", "£", "gbp"]


def parse_number(raw: str, locale: str = "auto") -> float | None:
    """Parse a number from a raw cell/string into a float.

    Args:
        raw: the raw text, e.g. "12.345,67", "(1,234)", "350,75 TL".
        locale: "tr" (comma=decimal), "us" (dot=decimal) or "auto" (detect).

    Returns:
        float, or None when the text carries no usable number.
    """
    if not isinstance(raw, str):
        return None

    s = raw.strip().lower()
    if s in _NULLISH:
        return None

    # Strip currency words/symbols.
    for cur in _CURRENCY:
        s = s.replace(cur, "")
    # Strip revised/preliminary suffixes and stray symbols.
    s = re.sub(r"[%rp*]+$", "", s.strip()).strip()

    # Parentheses denote a negative amount in accounting.
    negative = s.startswith("(") and s.endswith(")")
    if negative:
        s = s[1:-1].strip()
    if s.startswith("-"):
        negative = True
        s = s[1:].strip()

    s = s.replace(" ", "")
    if not s or not any(ch.isdigit() for ch in s):
        return None

    decimal_sep = _detect_decimal_separator(s, locale)
    if decimal_sep == ",":
        s = s.replace(".", "").replace(",", ".")
    else:  # "."
        s = s.replace(",", "")

    # Drop anything that is not part of a number now.
    s = re.sub(r"[^0-9.]", "", s)
    if s.count(".") > 1:  # leftover grouping dots — keep only the last as decimal
        head, _, tail = s.rpartition(".")
        s = head.replace(".", "") + "." + tail

    try:
        v = float(s)
    except ValueError:
        return None
    return -v if negative else v


def _detect_decimal_separator(s: str, locale: str) -> str:
    """Decide whether ',' or '.' is the decimal separator for this token."""
    if locale == "tr":
        return ","
    if locale == "us":
        return "."

    has_dot = "." in s
    has_comma = "," in s
    if has_dot and has_comma:
        # Whichever appears last is the decimal separator.
        return "," if s.rfind(",") > s.rfind(".") else "."
    if has_comma:
        # Only a comma: decimal if it looks like cents (<=2 trailing digits),
        # else it is a thousands separator.
        tail = s.split(",")[-1]
        return "," if len(tail) <= 2 else "."
    if has_dot:
        tail = s.split(".")[-1]
        # "1.234" with a 3-digit tail is almost always thousands (Turkish style).
        return "." if len(tail) <= 2 else ","
    return "."  # no separator at all
