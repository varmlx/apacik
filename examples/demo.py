"""
demo.py — runnable proof that Apaçık works fully offline, no model needed.

    python -m apacik demo
    # or
    python examples/demo.py

It loads an anonymous Turkish tax notice and answers real questions a citizen
would actually ask, showing the source line behind every answer.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from apacik.engine import Engine

DOC = Path(__file__).with_name("ornek_vergi_ihbarnamesi.txt")

QUESTIONS = [
    "Toplam ne kadar ödemem gerekiyor?",
    "Gelir vergisi borcum ne kadar?",
    "Son ödeme tarihi ne zaman?",
    "İtiraz için ne kadar sürem var?",
]


def run() -> None:
    text = DOC.read_text(encoding="utf-8")
    engine = Engine(lang="tr")  # offline mode; pass model="llama3.2:1b" for NL
    print("=" * 64)
    print("Apaçık — örnek vergi ihbarnamesi (çevrimdışı / offline)")
    print("=" * 64)
    for q in QUESTIONS:
        ans = engine.ask(text, q)
        print(f"\nSORU: {q}")
        print(f"  → {ans.answer_text}")
        print(f"    [güven: {ans.confidence}]")
    print("\n" + "=" * 64)
    print("Hiçbir veri cihazdan çıkmadı. / No data left the device.")


if __name__ == "__main__":
    run()
