"""
parser.py — document & table structure parsing.

Generalised from the dense-table parser the author built for the Sentient Arena
(OfficeQA) challenge. Official documents bury the number that matters inside a
table; this module locates tables (markdown-pipe or space-aligned), and pulls the
value at the intersection of a row label and a column label.

Everything is pure standard library and works on plain text extracted from a
PDF, an OCR pass, or a .txt file.
"""

from __future__ import annotations

import re

from .numbers import parse_number


def extract_table_blocks(text: str) -> list[str]:
    """Return the table-like blocks found in a document.

    Two shapes are recognised:
      1. markdown / pipe-delimited tables (>= 3 consecutive piped lines)
      2. number-dense plain-text blocks (>= 4 consecutive number-heavy lines)
    """
    blocks: list[str] = []
    lines = text.splitlines()

    # 1. Pipe-delimited tables.
    pipe_lines: set[int] = set()
    buf: list[str] = []
    for i, line in enumerate(lines):
        if "|" in line:
            buf.append(line)
            pipe_lines.add(i)
        else:
            if len(buf) >= 3:
                blocks.append("\n".join(buf))
            buf = []
    if len(buf) >= 3:
        blocks.append("\n".join(buf))

    # 2. Number-dense plain-text blocks (skipping lines already used by tables).
    buf2: list[str] = []
    for i, line in enumerate(lines):
        if i in pipe_lines:
            if len(buf2) >= 4:
                blocks.append("\n".join(buf2))
            buf2 = []
            continue
        toks = line.split()
        if not toks:
            if len(buf2) >= 4:
                blocks.append("\n".join(buf2))
            buf2 = []
            continue
        num_ratio = sum(1 for t in toks if re.search(r"\d", t)) / len(toks)
        if num_ratio >= 0.35:
            buf2.append(line)
        else:
            if len(buf2) >= 4:
                blocks.append("\n".join(buf2))
            buf2 = []
    if len(buf2) >= 4:
        blocks.append("\n".join(buf2))

    return blocks


def find_value_in_text(
    text: str,
    row_keyword: str,
    col_keyword: str,
    locale: str = "auto",
) -> float | None:
    """Find the cell value where a row label meets a column label.

    Tries pipe-delimited tables first (header column-mapping), then falls back to
    plain-text alignment using the character position of the column header.
    """
    row_kw = row_keyword.lower()
    col_kw = col_keyword.lower()
    lines = text.splitlines()

    # --- Pipe-delimited tables ---
    i = 0
    while i < len(lines):
        if "|" not in lines[i]:
            i += 1
            continue
        header = [c.strip() for c in lines[i].split("|") if c.strip()]
        col_idx = next((j for j, c in enumerate(header) if col_kw in c.lower()), None)
        if col_idx is None:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and "|" in lines[j]:
            if re.match(r"^[\|\s\-:]+$", lines[j]):
                j += 1
                continue
            cells = [c.strip() for c in lines[j].split("|") if c.strip()]
            if cells and row_kw in cells[0].lower() and col_idx < len(cells):
                return parse_number(cells[col_idx], locale)
            j += 1
        i = j

    # --- Plain-text fallback: align by the column header's character position ---
    header_pos: int | None = None
    for line in lines:
        if col_kw in line.lower() and not re.search(r"\d{4,}", line):
            header_pos = line.lower().find(col_kw)
            break

    for line in lines:
        if row_kw in line.lower():
            nums = list(re.finditer(r"[\(\-]?\d[\d.,]*\)?", line))
            if not nums:
                continue
            if header_pos is not None:
                closest = min(nums, key=lambda m: abs(m.start() - header_pos))
                return parse_number(closest.group(), locale)
            for m in nums:
                v = parse_number(m.group(), locale)
                if v is not None and abs(v) >= 0.1:
                    return v
    return None


def find_all_values_in_row(
    text: str,
    row_keyword: str,
    locale: str = "auto",
) -> list[tuple[str, float]]:
    """Return all (column-label, value) pairs from the first matching row."""
    row_kw = row_keyword.lower()
    lines = text.splitlines()
    results: list[tuple[str, float]] = []

    for i, line in enumerate(lines):
        if row_kw not in line.lower():
            continue

        # --- Pipe-delimited row ---
        if "|" in line:
            cells = [c.strip() for c in line.split("|") if c.strip()]
            if not cells or row_kw not in cells[0].lower():
                continue
            headers: list[str] = []
            for k in range(i - 1, max(i - 5, -1), -1):
                if "|" in lines[k] and not re.match(r"^[\|\s\-:]+$", lines[k]):
                    headers = [c.strip() for c in lines[k].split("|") if c.strip()]
                    break
            for j, cell in enumerate(cells[1:], 1):
                v = parse_number(cell, locale)
                if v is not None:
                    label = headers[j] if j < len(headers) else f"col_{j}"
                    results.append((label, v))
            if results:
                return results

        # --- Plain-text row ---
        num_matches = list(re.finditer(r"[\(\-]?\d[\d.,]*\)?", line))
        vals = [(m.start(), parse_number(m.group(), locale)) for m in num_matches]
        vals = [(pos, v) for pos, v in vals if v is not None]
        if not vals:
            continue
        for j, (_, v) in enumerate(vals):
            results.append((f"col_{j + 1}", v))
        if results:
            return results

    return results
