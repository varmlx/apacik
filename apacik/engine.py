"""
engine.py — the Apaçık reasoning core.

Given a document and a plain-language question, the engine:
  1. classifies what the user wants (an amount, a date, or an explanation),
  2. retrieves the most relevant passages locally,
  3. extracts the precise value from a table / line, and
  4. returns a transparent, source-cited answer.

If a local language model is available (Ollama on localhost), it is used to
phrase the final answer naturally. If not, the engine returns a clear structured
answer instead — so it ALWAYS works fully offline, with zero third-party deps.
Transparency is intentional: a tool that handles someone's tax notice must show
exactly which line its answer came from.
"""

from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass

from . import retriever
from .languages import get_pack
from .numbers import parse_number

_DATE_RE = re.compile(r"\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b")
_DURATION_RE = re.compile(r"\b\d{1,3}\s*(gün|gun|day|days|ay|month|months|yıl|year|years)\b")


@dataclass
class Answer:
    question: str
    answer_text: str
    value: float | None = None
    source_line: str = ""
    confidence: str = "low"  # low | medium | high
    used_llm: bool = False


class Engine:
    def __init__(self, lang: str = "tr", model: str | None = None):
        self.pack = get_pack(lang)
        self.lang = lang
        self.model = model  # e.g. "llama3.2:1b"; None = structured (offline) mode

    # ----- public API -------------------------------------------------------

    def ask(self, text: str, question: str) -> Answer:
        qtype = self._classify(question)
        passages = retriever.search(text, question, top_k=4, pack=self.pack)
        context = "\n\n".join(p["passage"] for p in passages) or text[:1500]

        if qtype == "amount":
            ans = self._answer_amount(text, question)
        elif qtype == "date":
            ans = self._answer_date(text, question)
        else:
            ans = self._answer_text(passages, question)

        # Optionally let a local model phrase it naturally, grounded in context.
        if self.model:
            llm = self._ask_local_model(question, context)
            if llm:
                ans.answer_text = llm
                ans.used_llm = True
        return ans

    # ----- question classification -----------------------------------------

    def _classify(self, question: str) -> str:
        q = question.lower()
        if any(w in q for w in self.pack.date_words):
            return "date"
        if any(w in q for w in self.pack.amount_words):
            return "amount"
        return "text"

    def _content_terms(self, question: str) -> list[str]:
        qa_words = {
            w
            for phrase in (self.pack.amount_words + self.pack.date_words)
            for w in phrase.split()
        }
        return [
            t for t in retriever.tokenize(question)
            if t not in self.pack.stopwords and len(t) >= 3 and t not in qa_words
        ]

    # ----- answer strategies -----------------------------------------------

    def _answer_amount(self, text: str, question: str) -> Answer:
        terms = self._content_terms(question)
        wants_total = any(tw in question.lower() for tw in self.pack.total_words)
        best_line, best_val, best_score = "", None, -1.0

        for line in text.splitlines():
            ll = line.lower()
            nums = [parse_number(m.group(), self.lang)
                    for m in re.finditer(r"[\(\-]?\d[\d.,]*\)?", line)]
            nums = [n for n in nums if n is not None]
            if not nums:
                continue
            score = sum(1 for t in terms if t in ll)
            if wants_total and any(tw in ll for tw in self.pack.total_words):
                score += 2
            if score > best_score:
                # For amount rows the relevant figure is usually the last column.
                best_line, best_val, best_score = line.strip(), nums[-1], score

        if best_val is None:
            return Answer(question, self._msg("not_found"), confidence="low")
        conf = "high" if best_score >= 2 else "medium" if best_score >= 1 else "low"
        return Answer(
            question=question,
            answer_text=self._msg("amount", value=self._fmt(best_val), line=best_line),
            value=best_val,
            source_line=best_line,
            confidence=conf,
        )

    def _answer_date(self, text: str, question: str) -> Answer:
        terms = self._content_terms(question) + [
            t for syn in self.pack.expand(question) for t in syn.split()
        ]
        ql = question.lower()
        wants_duration = any(w in ql for w in ("süre", "sürem", "gün", "how long", "day"))

        lines = text.splitlines()
        best_line, best_hit, best_score = "", "", -1.0
        for i, line in enumerate(lines):
            ll = line.lower()
            date = _DATE_RE.search(line)
            dur = _DURATION_RE.search(ll)
            if not (date or dur):
                continue
            kind = "duration" if dur else "date"
            hit = dur.group() if dur else date.group()
            # Score by content-term hits in a small window around the line.
            window = " ".join(lines[max(0, i - 1):i + 2]).lower()
            score = float(sum(1 for t in terms if t in window))
            # Match the user's intent: duration question -> prefer a duration.
            if wants_duration and kind == "duration":
                score += 3
            elif not wants_duration and kind == "date":
                score += 1
            if score > best_score:
                best_line, best_hit, best_score = line.strip(), hit, score

        if not best_hit:
            return Answer(question, self._msg("not_found"), confidence="low")
        conf = "high" if best_score >= 3 else "medium" if best_score >= 1 else "low"
        return Answer(
            question=question,
            answer_text=self._msg("date", value=best_hit, line=best_line),
            source_line=best_line,
            confidence=conf,
        )

    def _answer_text(self, passages: list[dict], question: str) -> Answer:
        if not passages:
            return Answer(question, self._msg("not_found"), confidence="low")
        top = passages[0]["passage"].strip()
        return Answer(
            question=question,
            answer_text=self._msg("text", line=top),
            source_line=top.splitlines()[0] if top else "",
            confidence="medium" if passages[0]["score"] > 0 else "low",
        )

    # ----- optional local model --------------------------------------------

    def _ask_local_model(self, question: str, context: str) -> str | None:
        """Call a local Ollama model. Returns None if unavailable (offline-safe)."""
        prompt = (
            "Sen resmî belgeleri sade dille açıklayan bir asistansın. "
            "SADECE aşağıdaki belgeye dayanarak, kısa ve net cevap ver. "
            "Belgede yoksa 'belgede bulunamadı' de.\n\n"
            f"BELGE:\n{context}\n\nSORU: {question}\nCEVAP:"
        )
        payload = json.dumps({
            "model": self.model, "prompt": prompt, "stream": False,
        }).encode("utf-8")
        try:
            req = urllib.request.Request(
                "http://localhost:11434/api/generate",
                data=payload, headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return (data.get("response") or "").strip() or None
        except Exception:
            return None  # no local model -> structured answer is used instead

    # ----- localized message templates -------------------------------------

    def _fmt(self, v: float) -> str:
        if self.lang == "tr":
            s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            return s
        return f"{v:,.2f}"

    def _msg(self, kind: str, **kw) -> str:
        tr = {
            "amount": "İlgili tutar: {value}. (Kaynak satır: “{line}”)",
            "date": "İlgili tarih/süre: {value}. (Kaynak satır: “{line}”)",
            "text": "Belgede bununla ilgili bölüm:\n{line}",
            "not_found": "Bu bilgi belgede net olarak bulunamadı.",
        }
        en = {
            "amount": "Relevant amount: {value}. (Source line: “{line}”)",
            "date": "Relevant date/period: {value}. (Source line: “{line}”)",
            "text": "Relevant part of the document:\n{line}",
            "not_found": "This information was not clearly found in the document.",
        }
        table = tr if self.lang == "tr" else en
        return table[kind].format(**kw)
