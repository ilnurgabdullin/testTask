from app.money import NBSP, format_rub


def test_formats_whole_rubles_with_thousands_separator():
    assert format_rub(13_178_600) == f"131{NBSP}786{NBSP}₽"
    assert format_rub(203_800) == f"2{NBSP}038{NBSP}₽"


def test_formats_zero_and_small_amounts():
    assert format_rub(0) == f"0{NBSP}₽"
    assert format_rub(50) == f"0,50{NBSP}₽"


def test_formats_kopecks_and_large_sums():
    assert format_rub(123_456) == f"1{NBSP}234,56{NBSP}₽"
    assert format_rub(10_000_000_000) == f"100{NBSP}000{NBSP}000{NBSP}₽"


def test_formats_negative_amount():
    assert format_rub(-150) == f"−1,50{NBSP}₽"
