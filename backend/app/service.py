"""Сборка view-модели заявки для покупателя: статусы, позиции, итоги, счёт.

Вся бизнес-логика прототипа — здесь и в scenarios.py. Функции чистые:
на вход словарь заявки и сценарий, на выход — OrderView.
"""

from typing import Any

from .models import (
    Action,
    ActionButton,
    Invoice,
    Item,
    Offer,
    OrderView,
    Payer,
    Payment,
    PaymentCode,
    Processing,
    ProcessingCode,
    ScenarioInfo,
    Step,
    StepState,
    Totals,
)
from .money import format_rub
from .repository import load_order
from .scenarios import DEMO_ITEM_OFFERS, DEMO_SCENARIOS
from .text import plural_ru

# Макро-шаги степпера. Ветка «Нужно уточнение» — подсостояние шага «Подбор товаров».
MACRO_STEPS: list[tuple[str, str]] = [
    ("received", "Заявка получена"),
    ("matching", "Подбор товаров"),
    ("offer_ready", "Предложение готово"),
    ("shipping", "Отгрузка"),
    ("completed", "Выполнена"),
]
STEP_INDEX = {key: index for index, (key, _) in enumerate(MACRO_STEPS)}

# Сценарии, в которых подбор полностью завершён (включая демо-позицию № 10).
MATCHED_SCENARIOS = {
    ProcessingCode.offer_ready,
    ProcessingCode.shipping,
    ProcessingCode.completed,
}


def default_scenario(order: dict[str, Any]) -> ProcessingCode:
    """Базовое состояние вычисляется по данным заявки, а не задаётся вручную."""
    if any(item["status"] == "pending" for item in order["items"]):
        return ProcessingCode.matching
    if order.get("paymentStatus") == "paid":
        return ProcessingCode.shipping
    return ProcessingCode.offer_ready


def list_scenarios(order: dict[str, Any] | None = None) -> list[ScenarioInfo]:
    order = order or load_order()
    default = default_scenario(order)
    return [
        ScenarioInfo(
            code=entry["code"],
            title=entry["title"],
            description=entry["description"],
            is_default=entry["code"] == default,
        )
        for entry in DEMO_SCENARIOS
    ]


def build_order_view(order: dict[str, Any], scenario: ProcessingCode | None = None) -> OrderView:
    chosen = scenario or default_scenario(order)
    items = _build_items(order, chosen)
    totals = _build_totals(items, order.get("currency", "RUB"))
    invoice = _build_invoice(order, chosen)
    processing = _build_processing(chosen, items, totals, order["payer"]["email"], order["invoice"]["number"])
    payment = _build_payment(chosen)
    return OrderView(
        number=order["number"],
        scenario=chosen,
        processing=processing,
        payment=payment,
        totals=totals,
        items=items,
        invoice=invoice,
        payer=Payer.model_validate(order["payer"]),
    )


def _build_items(order: dict[str, Any], scenario: ProcessingCode) -> list[Item]:
    items: list[Item] = []
    for raw in order["items"]:
        offer = _build_offer(raw, scenario)
        items.append(
            Item(
                id=raw["id"],
                client_name=raw["clientName"],
                quantity=raw["quantity"],
                unit=raw["unit"],
                status="matched" if offer is not None else "pending",
                offer=offer,
            )
        )
    return items


def _build_offer(raw: dict[str, Any], scenario: ProcessingCode) -> Offer | None:
    if scenario is ProcessingCode.received:
        return None  # подбор ещё не начался: ни одна позиция не оценена

    if raw["status"] == "matched":
        unit_price = raw["unitPriceKopecks"]
        return Offer(
            supplier_name=raw["supplierName"],
            supplier_sku=raw["supplierSku"],
            unit_price_kopecks=unit_price,
            line_total_kopecks=unit_price * raw["quantity"],
            shipping_eta=raw["shippingEta"],
        )

    demo = DEMO_ITEM_OFFERS.get(raw["id"])
    if scenario in MATCHED_SCENARIOS and demo is not None:
        unit_price = demo["unitPriceKopecks"]
        return Offer(
            supplier_name=demo["supplierName"],
            supplier_sku=demo["supplierSku"],
            unit_price_kopecks=unit_price,
            line_total_kopecks=unit_price * raw["quantity"],
            shipping_eta=demo["shippingEta"],
        )
    return None


def _build_totals(items: list[Item], currency: str) -> Totals:
    matched = [item for item in items if item.offer is not None]
    pending = [item for item in items if item.offer is None]
    estimated = sum(item.offer.line_total_kopecks for item in matched if item.offer is not None)
    pending_quantity = sum(item.quantity for item in pending)

    if not matched:
        note = "Стоимость пока не рассчитана: подбор ещё не начался, ни одна позиция пока не оценена."
    elif pending:
        numbers = ", ".join(f"№ {item.id}" for item in pending)
        if len(pending) == 1:
            only = pending[0]
            pending_text = f"Позиция {numbers} ({only.quantity} {only.unit}) пока без цены: её стоимость не входит в сумму"
        else:
            pending_text = f"Позиции {numbers} ({pending_quantity} {pending[0].unit}) пока без цены: их стоимость не входит в сумму"
        note = (
            f"В итог входят {len(matched)} из {len(items)} позиций — только подобранные. "
            f"{pending_text}, поэтому итог предварительный и может измениться."
        )
    else:
        note = f"Итог окончательный: все {len(items)} позиций подобраны и включены в счёт."

    return Totals(
        currency=currency,
        estimated_kopecks=estimated,
        matched_count=len(matched),
        total_count=len(items),
        pending_count=len(pending),
        pending_quantity=pending_quantity,
        is_preliminary=bool(pending),
        note=note,
    )


def _build_steps(scenario: ProcessingCode, totals: Totals) -> list[Step]:
    active_key = "matching" if scenario is ProcessingCode.clarification else scenario.value
    active_index = STEP_INDEX[active_key]
    steps: list[Step] = []
    for index, (key, label) in enumerate(MACRO_STEPS):
        if scenario is ProcessingCode.completed or index < active_index:
            state = StepState.done
        elif index == active_index:
            state = StepState.current
        else:
            state = StepState.upcoming
        steps.append(Step(key=key, label=label, state=state, note=_step_note(key, scenario, totals)))
    return steps


def _step_note(key: str, scenario: ProcessingCode, totals: Totals) -> str | None:
    if key != "matching":
        return None
    if scenario is ProcessingCode.clarification:
        return "Нужно уточнение"
    return f"{totals.matched_count} из {totals.total_count}"


def _build_processing(
    scenario: ProcessingCode,
    items: list[Item],
    totals: Totals,
    payer_email: str,
    invoice_number: str,
) -> Processing:
    steps = _build_steps(scenario, totals)

    if scenario is ProcessingCode.received:
        return Processing(
            code=scenario,
            title="Заявка получена",
            summary="Мы получили вашу заявку и передали её менеджеру. Подбор товаров ещё не начался.",
            next_step=f"Начнём подбирать товары у поставщиков и напишем на {payer_email}, когда появится предложение.",
            action_required=False,
            steps=steps,
        )

    if scenario is ProcessingCode.matching:
        pending_word = plural_ru(totals.pending_count, "позицию", "позиции", "позиций")
        return Processing(
            code=scenario,
            title="Подбираем товары",
            summary=(
                f"Подбираем товары поставщиков под вашу заявку: уже подобрано "
                f"{totals.matched_count} из {totals.total_count} позиций, осталось подобрать "
                f"{totals.pending_count} {pending_word}."
            ),
            next_step=f"Когда подберём последнюю позицию, итог станет окончательным — мы обновим счёт и напишем на {payer_email}.",
            action_required=False,
            steps=steps,
        )

    if scenario is ProcessingCode.clarification:
        pending_item = next(item for item in items if item.offer is None)
        demo = DEMO_ITEM_OFFERS[pending_item.id]
        demo_total = demo["unitPriceKopecks"] * pending_item.quantity
        description = (
            f"Поставщик не нашёл точного соответствия позиции «{pending_item.client_name}» "
            f"({pending_item.quantity} {pending_item.unit}). Предлагаем заменить её на "
            f"«{demo['supplierName']}» (артикул {demo['supplierSku']}) по цене "
            f"{format_rub(demo['unitPriceKopecks'])} за {pending_item.unit} — "
            f"{format_rub(demo_total)} за {pending_item.quantity} {pending_item.unit}. "
            f"Срок отгрузки — {demo['shippingEta']}."
        )
        action = Action(
            title=f"Согласуйте замену по позиции № {pending_item.id}",
            description=description,
            primary=ActionButton(
                label="Согласовать замену",
                action="approve_substitution",
                target_scenario=ProcessingCode.offer_ready.value,
            ),
            secondary_text="Если замена не подходит, ответьте на письмо менеджера — предложим другой вариант.",
        )
        return Processing(
            code=scenario,
            title="Нужно ваше уточнение",
            summary=(
                f"Подобрано {totals.matched_count} из {totals.total_count} позиций. "
                f"По позиции № {pending_item.id} «{pending_item.client_name}» нужно ваше решение — "
                f"без него не сможем завершить подбор."
            ),
            next_step="Как только согласуете замену, мы завершим подбор, зафиксируем окончательный итог и обновим счёт.",
            action_required=True,
            action=action,
            steps=steps,
        )

    if scenario is ProcessingCode.offer_ready:
        action = Action(
            title="Проверьте предложение и оплатите счёт",
            description=(
                f"Счёт № {invoice_number} готов и включает все {totals.total_count} позиций. "
                f"После оплаты передадим заказ в отгрузку — сроки указаны в каждой позиции."
            ),
            primary=ActionButton(label="Скачать счёт PDF", action="download_invoice"),
        )
        return Processing(
            code=scenario,
            title="Предложение готово",
            summary=f"Все {totals.total_count} позиций подобраны. Проверьте предложение и скачайте счёт — итог окончательный.",
            next_step="Оплатите счёт, и мы передадим заказ в отгрузку.",
            action_required=True,
            action=action,
            steps=steps,
        )

    if scenario is ProcessingCode.shipping:
        return Processing(
            code=scenario,
            title="Собираем и отгружаем",
            summary="Оплата получена — собираем и отгружаем заказ. Сроки отгрузки указаны в каждой позиции.",
            next_step="Когда все позиции будут отгружены, заявка получит статус «Выполнена».",
            action_required=False,
            steps=steps,
        )

    return Processing(
        code=scenario,
        title="Заявка выполнена",
        summary=f"Все {totals.total_count} позиций отгружены, заявка закрыта.",
        next_step="Если появятся вопросы по отгрузке, ответьте на письмо менеджера.",
        action_required=False,
        steps=steps,
    )


def _build_payment(scenario: ProcessingCode) -> Payment:
    if scenario is ProcessingCode.received:
        return Payment(
            code=PaymentCode.not_issued,
            title="Счёт не выставлен",
            note="Оплата пока не требуется: сначала подберём товары и выставим счёт.",
        )
    if scenario in (ProcessingCode.matching, ProcessingCode.clarification):
        return Payment(
            code=PaymentCode.unpaid,
            title="Не оплачен",
            note="Счёт предварительный: в нём только уже подобранные позиции. Оплата пока не требуется — сначала подберём все позиции.",
        )
    if scenario is ProcessingCode.offer_ready:
        return Payment(
            code=PaymentCode.unpaid,
            title="Не оплачен",
            note="Счёт окончательный и готов к оплате. После оплаты передадим заказ в отгрузку.",
        )
    return Payment(
        code=PaymentCode.paid,
        title="Оплачен",
        note="Оплата по счёту получена.",
    )


def _build_invoice(order: dict[str, Any], scenario: ProcessingCode) -> Invoice:
    raw = order["invoice"]
    if scenario is ProcessingCode.received:
        return Invoice(
            available=False,
            number=None,
            filename=None,
            download_url=None,
            is_training=raw["isTraining"],
            note="Счёт появится после того, как мы подберём товары.",
        )
    return Invoice(
        available=True,
        number=raw["number"],
        filename=raw["filename"],
        download_url=f"/api/orders/{order['number']}/invoice",
        is_training=raw["isTraining"],
        note=raw["note"],
    )
