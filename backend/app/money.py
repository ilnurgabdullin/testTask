"""Форматирование денег и склонение слов для текстов ответа."""

NBSP = "\u00a0"


def format_rub(kopecks: int) -> str:
    """Переводит копейки в строку вида «131 786 ₽» (с неразрывными пробелами)."""
    sign = "−" if kopecks < 0 else ""
    rubles, cents = divmod(abs(kopecks), 100)
    groups = f"{rubles:,}".replace(",", NBSP)
    if cents:
        return f"{sign}{groups},{cents:02d}{NBSP}₽"
    return f"{sign}{groups}{NBSP}₽"
