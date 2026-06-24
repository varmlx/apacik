"""
cli.py — command line interface.

    python -m apacik ask <document> "<question>" [--lang tr] [--model llama3.2:1b]
    python -m apacik demo

Reads .txt directly. For PDFs, extract text first (e.g. `pdftotext`) — kept out
of the core so the engine has zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .engine import Engine


def _read_document(path: str) -> str:
    p = Path(path)
    if not p.exists():
        sys.exit(f"Belge bulunamadı / file not found: {path}")
    if p.suffix.lower() == ".pdf":
        sys.exit(
            "PDF doğrudan desteklenmiyor. Önce metne çevirin / convert first:\n"
            f"    pdftotext -layout \"{path}\" out.txt"
        )
    return p.read_text(encoding="utf-8", errors="replace")


def _print_answer(ans) -> None:
    bar = {"high": "●●●", "medium": "●●○", "low": "●○○"}.get(ans.confidence, "○○○")
    print()
    print(ans.answer_text)
    print()
    print(f"  güven / confidence: {bar} ({ans.confidence})"
          + ("  · yerel model / local model" if ans.used_llm else "  · çevrimdışı / offline"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apacik", description="Apaçık — resmî belgeleri anla.")
    sub = parser.add_subparsers(dest="cmd")

    ask = sub.add_parser("ask", help="Bir belgeye soru sor / ask a document a question")
    ask.add_argument("document")
    ask.add_argument("question")
    ask.add_argument("--lang", default="tr", choices=["tr", "en"])
    ask.add_argument("--model", default=None, help="Local Ollama model (optional)")

    sub.add_parser("demo", help="Örnek belge ile demo / run the bundled demo")

    args = parser.parse_args(argv)

    if args.cmd == "ask":
        text = _read_document(args.document)
        ans = Engine(lang=args.lang, model=args.model).ask(text, args.question)
        _print_answer(ans)
        return 0

    if args.cmd == "demo":
        from examples.demo import run as run_demo  # type: ignore
        run_demo()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
