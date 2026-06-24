"""
languages.py — language packs.

A "language pack" is just data: synonyms that expand a user's question, plus the
keyword groups Apaçık uses to recognise what KIND of thing is being asked about
(an amount, a date, a deadline). Adding a new underserved language means adding a
dict here — no code changes. Turkish ships first.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LanguagePack:
    code: str
    name: str
    # question word -> related document words
    synonyms: dict[str, list[str]] = field(default_factory=dict)
    # words that signal the user wants a money amount
    amount_words: list[str] = field(default_factory=list)
    # words that signal the user wants a date / deadline
    date_words: list[str] = field(default_factory=list)
    # words that signal "total / grand total" rows
    total_words: list[str] = field(default_factory=list)
    # stopwords removed before keyword matching
    stopwords: set[str] = field(default_factory=set)

    def expand(self, query: str) -> list[str]:
        q = query.lower()
        extra: list[str] = []
        for key, syns in self.synonyms.items():
            if key in q:
                extra.extend(syns)
        return extra


TURKISH = LanguagePack(
    code="tr",
    name="Türkçe",
    synonyms={
        "borç": ["tahakkuk", "ödenecek", "tutar", "bakiye", "toplam"],
        "vergi": ["gelir vergisi", "damga vergisi", "kdv", "ötv", "tahakkuk"],
        "ceza": ["vergi ziyaı", "usulsüzlük", "idari para cezası"],
        "faiz": ["gecikme faizi", "gecikme zammı"],
        "ödeme": ["son ödeme", "tahsilat", "vade", "ödenecek"],
        "iade": ["geri ödeme", "mahsup", "fazla ödeme"],
        "toplam": ["genel toplam", "tutar", "ödenecek"],
        "tarih": ["son ödeme tarihi", "vade tarihi", "tebliğ tarihi"],
        "itiraz": ["dava", "vergi mahkemesi", "şikayet", "süre"],
    },
    amount_words=[
        "ne kadar", "kaç", "tutar", "borç", "toplam", "ücret", "bedel",
        "lira", "tl", "miktar", "ödemem", "ödeyeceğim",
    ],
    date_words=[
        "ne zaman", "tarih", "son ödeme", "vade", "gün", "süre", "kaça kadar",
    ],
    total_words=["genel toplam", "toplam", "ödenecek", "tutar"],
    stopwords={
        "ne", "kadar", "ne", "nedir", "ne", "için", "ile", "bir", "bu", "şu",
        "ben", "benim", "mı", "mi", "mu", "mü", "var", "ne", "kaç", "olan",
    },
)

ENGLISH = LanguagePack(
    code="en",
    name="English",
    synonyms={
        "debt": ["amount due", "balance", "payable", "outstanding", "total"],
        "tax": ["income tax", "stamp duty", "vat", "levy", "assessment"],
        "penalty": ["fine", "surcharge"],
        "interest": ["late interest", "default interest"],
        "payment": ["due date", "deadline", "payable", "collection"],
        "refund": ["repayment", "rebate", "overpayment"],
        "total": ["grand total", "amount due", "sum"],
        "date": ["due date", "deadline", "notice date"],
        "appeal": ["dispute", "objection", "court", "deadline"],
    },
    amount_words=[
        "how much", "amount", "owe", "debt", "total", "fee", "cost", "balance",
    ],
    date_words=["when", "date", "deadline", "due", "day", "days", "by when"],
    total_words=["grand total", "total", "amount due", "sum"],
    stopwords={"how", "much", "what", "is", "the", "a", "my", "do", "i", "for"},
)

PACKS = {p.code: p for p in (TURKISH, ENGLISH)}


def get_pack(code: str) -> LanguagePack:
    return PACKS.get(code, TURKISH)
