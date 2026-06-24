from pathlib import Path

from apacik.engine import Engine

DOC = Path(__file__).resolve().parent.parent / "examples" / "ornek_vergi_ihbarnamesi.txt"


def _engine_and_text():
    return Engine(lang="tr"), DOC.read_text(encoding="utf-8")


def test_grand_total():
    eng, text = _engine_and_text()
    ans = eng.ask(text, "Toplam ne kadar ödemem gerekiyor?")
    assert ans.value == 20305.85


def test_specific_row():
    eng, text = _engine_and_text()
    ans = eng.ask(text, "Gelir vergisi borcum ne kadar?")
    assert ans.value == 13695.0


def test_due_date():
    eng, text = _engine_and_text()
    ans = eng.ask(text, "Son ödeme tarihi ne zaman?")
    assert "30.04.2026" in ans.answer_text


def test_appeal_duration():
    eng, text = _engine_and_text()
    ans = eng.ask(text, "İtiraz için ne kadar sürem var?")
    assert "30 gün" in ans.answer_text
