"""Склонение слов для текстов ответа."""


def plural_ru(count: int, one: str, few: str, many: str) -> str:
    """plural_ru(5, 'позиция', 'позиции', 'позиций') → 'позиций'."""
    n = abs(count) % 100
    if 11 <= n <= 14:
        return many
    n %= 10
    if n == 1:
        return one
    if 2 <= n <= 4:
        return few
    return many
