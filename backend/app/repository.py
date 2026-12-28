"""Доступ к данным прототипа: заявка и файл счёта лежат рядом, в пакете app/data."""

import json
from functools import cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent / "data"


@cache
def load_order() -> dict[str, Any]:
    return json.loads((DATA_DIR / "order.json").read_text(encoding="utf-8"))


def find_order(number: str) -> dict[str, Any] | None:
    order = load_order()
    return order if order["number"] == number else None


def invoice_path() -> Path:
    return DATA_DIR / load_order()["invoice"]["filename"]
