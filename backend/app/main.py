"""FastAPI-мок кабинета покупателя: заявка, демо-состояния, счёт."""

from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse

from .models import OrderView, ProcessingCode, ScenarioInfo
from .repository import find_order, invoice_path
from .service import build_order_view, list_scenarios

app = FastAPI(
    title="Кабинет покупателя — API прототипа",
    description=(
        "Учебный мок-бэкенд заявки № 853933. Отдаёт заявку, статусы обработки и оплаты, "
        "товарные позиции, итоги и PDF-счёт. Данные вымышленные."
    ),
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


@app.middleware("http")
async def no_store(request: Request, call_next: Any) -> Response:
    """Ответы API не кэшируем: статусы и сценарии должны быть всегда свежими."""
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "no-store")
    return response


def _require_order(number: str) -> dict[str, Any]:
    order = find_order(number)
    if order is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return order


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/demo/scenarios", response_model=list[ScenarioInfo])
def demo_scenarios() -> list[ScenarioInfo]:
    return list_scenarios()


@app.get("/api/orders/{number}", response_model=OrderView)
def get_order(
    number: str,
    state: ProcessingCode | None = Query(
        default=None,
        description="Демо-состояние заявки. Если не указано — вычисляется по данным заявки.",
    ),
) -> OrderView:
    order = _require_order(number)
    return build_order_view(order, state)


@app.get(
    "/api/orders/{number}/invoice",
    response_class=FileResponse,
    responses={404: {"description": "Заявка не найдена"}, 200: {"content": {"application/pdf": {}}}},
)
def download_invoice(number: str) -> FileResponse:
    order = _require_order(number)
    path = invoice_path()
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Файл счёта не найден")
    return FileResponse(path, media_type="application/pdf", filename=order["invoice"]["filename"])
