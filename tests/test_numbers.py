from apacik.numbers import parse_number


def test_turkish_format():
    assert parse_number("12.450,00") == 12450.0
    assert parse_number("1.280,10") == 1280.1
    assert parse_number("350,75") == 350.75


def test_us_format():
    assert parse_number("12,345.67", locale="us") == 12345.67
    assert parse_number("1,000", locale="us") == 1000.0


def test_auto_detect():
    assert parse_number("20.305,85") == 20305.85   # tr style
    assert parse_number("20,305.85") == 20305.85   # us style
    assert parse_number("1.234") == 1234.0          # thousands, not 1.234


def test_currency_and_signs():
    assert parse_number("19.025,75 TL") == 19025.75
    assert parse_number("(1.234,00)") == -1234.0
    assert parse_number("₺ 5.000,00") == 5000.0


def test_nullish():
    assert parse_number("—") is None
    assert parse_number("yok") is None
    assert parse_number("") is None
    assert parse_number("n/a") is None
