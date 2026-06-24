# Contributing to Apaçık

Thanks for helping make official documents understandable to everyone.

## The most valuable contribution: a new language pack

Apaçık is built so adding an underserved language requires **no code changes** —
just data. Open [`apacik/languages.py`](apacik/languages.py) and add a
`LanguagePack`:

```python
SWAHILI = LanguagePack(
    code="sw",
    name="Kiswahili",
    synonyms={"deni": ["malipo", "jumla", "kiasi"]},  # question word -> doc words
    amount_words=["kiasi gani", "deni", "jumla"],       # signals an amount
    date_words=["lini", "tarehe", "mwisho"],            # signals a date/deadline
    total_words=["jumla kuu", "jumla"],
    stopwords={"ni", "gani", "ya"},
)
```

Then register it in `PACKS`. Add a small anonymous sample document under
`examples/` and a test mirroring `tests/test_engine.py`.

## Development

```bash
python -m apacik demo            # smoke test, no deps
pip install -r requirements-dev.txt
pytest -q                        # run the suite
```

## Principles (please keep these intact)

1. **The core stays offline.** No network calls in `numbers.py`, `parser.py`,
   `retriever.py`, or the non-LLM paths of `engine.py`. The optional model talks
   only to `localhost`.
2. **No heavy dependencies in the core.** It must run on a cheap laptop.
3. **Every answer cites its source.** Never return a number without the line it
   came from.
4. **Sample documents must be fully anonymous** — no real personal data, ever.

## Reporting a wrong answer

Open an issue with: the (anonymised) document snippet, the question, the answer
you got, and the answer you expected. Wrong-number bugs are top priority.
