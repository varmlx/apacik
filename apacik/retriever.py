"""
retriever.py — lightweight, memory-safe passage retrieval.

Generalised from the streaming corpus search the author wrote for the Sentient
Arena (OfficeQA) challenge. There the lesson was hard-won: an eager global index
OOM-killed the 8 GB eval container, so search was rewritten to stream and keep
peak memory near one document. The same discipline matters here — Apaçık must run
on a cheap laptop, so retrieval never loads more than it needs.

For a single official document we split it into passages and score them by
expanded-query term frequency. No embeddings, no network, no heavy index.
"""

from __future__ import annotations

import math
import re

from .languages import LanguagePack, get_pack


def tokenize(text: str) -> list[str]:
    # \w with re.UNICODE keeps Turkish letters (ç, ş, ğ, ı, ö, ü).
    return re.findall(r"\w+", text.lower(), re.UNICODE)


def split_passages(text: str, max_chars: int = 400) -> list[str]:
    """Split a document into overlapping-free passages on blank lines / size."""
    raw_blocks = re.split(r"\n\s*\n", text)
    passages: list[str] = []
    for block in raw_blocks:
        block = block.strip()
        if not block:
            continue
        if len(block) <= max_chars:
            passages.append(block)
            continue
        # Long block: chunk by lines without splitting a line.
        cur: list[str] = []
        size = 0
        for line in block.splitlines():
            if size + len(line) > max_chars and cur:
                passages.append("\n".join(cur))
                cur, size = [], 0
            cur.append(line)
            size += len(line) + 1
        if cur:
            passages.append("\n".join(cur))
    return passages


def search(
    text: str,
    query: str,
    top_k: int = 4,
    pack: LanguagePack | None = None,
) -> list[dict]:
    """Return the top_k most relevant passages of a single document."""
    pack = pack or get_pack("tr")
    passages = split_passages(text)
    if not passages:
        return []

    q_terms = set(tokenize(query)) - pack.stopwords
    q_terms |= {t for syn in pack.expand(query) for t in tokenize(syn)}
    q_terms = {t for t in q_terms if len(t) >= 2}
    if not q_terms:
        return [{"passage": p, "score": 0.0, "index": i} for i, p in enumerate(passages[:top_k])]

    scored: list[tuple[float, int, str]] = []
    for idx, passage in enumerate(passages):
        pl = passage.lower()
        tf = sum(pl.count(t) for t in q_terms)
        if tf == 0:
            continue
        score = tf / (1.0 + math.log(max(len(passage), 1)))
        scored.append((score, idx, passage))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [
        {"passage": p, "score": round(s, 4), "index": i}
        for (s, i, p) in scored[:top_k]
    ]
