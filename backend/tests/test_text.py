import pytest

from app.text import plural_ru

FORMS = ("позиция", "позиции", "позиций")


@pytest.mark.parametrize(
    ("count", "expected"),
    [
        (0, "позиций"),
        (1, "позиция"),
        (2, "позиции"),
        (4, "позиции"),
        (5, "позиций"),
        (11, "позиций"),
        (12, "позиций"),
        (21, "позиция"),
        (22, "позиции"),
        (102, "позиции"),
        (111, "позиций"),
    ],
)
def test_plural_ru(count, expected):
    assert plural_ru(count, *FORMS) == expected
