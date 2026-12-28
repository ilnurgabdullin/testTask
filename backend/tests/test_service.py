import pytest

from app.models import PaymentCode, ProcessingCode, StepState
from app.money import NBSP
from app.repository import load_order
from app.scenarios import DEMO_SCENARIOS
from app.service import build_order_view, default_scenario, list_scenarios

ALL_SCENARIOS = [entry["code"] for entry in DEMO_SCENARIOS]

EXPECTED_ESTIMATES = {
    ProcessingCode.received: 0,
    ProcessingCode.matching: 13_178_600,
    ProcessingCode.clarification: 13_178_600,
    ProcessingCode.offer_ready: 13_674_600,
    ProcessingCode.shipping: 13_674_600,
    ProcessingCode.completed: 13_674_600,
}


@pytest.fixture
def order() -> dict:
    return load_order()


def test_source_order_is_consistent(order):
    """Инварианты исходных данных: на них строятся и тексты, и тесты."""
    assert order["number"] == "853933"
    assert len(order["items"]) == order["totalCount"] == 10
    matched = [item for item in order["items"] if item["status"] == "matched"]
    pending = [item for item in order["items"] if item["status"] == "pending"]
    assert len(matched) == order["processedCount"] == 9
    assert [item["id"] for item in pending] == [10]
    assert pending[0]["supplierName"] is None
    assert sum(item["lineTotalKopecks"] for item in matched) == order["totalKopecks"] == 13_178_600
    for item in matched:
        assert item["unitPriceKopecks"] * item["quantity"] == item["lineTotalKopecks"]


def test_default_scenario_is_derived_from_order_data(order):
    assert default_scenario(order) is ProcessingCode.matching


def test_default_view_matches_source_order(order):
    view = build_order_view(order)

    assert view.scenario is ProcessingCode.matching
    assert view.totals.matched_count == 9
    assert view.totals.total_count == 10
    assert view.totals.pending_count == 1
    assert view.totals.pending_quantity == 4
    assert view.totals.estimated_kopecks == 13_178_600 == order["totalKopecks"]
    assert view.totals.is_preliminary is True
    assert "может измениться" in view.totals.note
    assert "№ 10 (4 шт.)" in view.totals.note

    pending = [item for item in view.items if item.status == "pending"]
    assert [item.id for item in pending] == [10]
    assert pending[0].offer is None
    assert pending[0].client_name == "Тройник DN160/110 45°"
    assert pending[0].quantity == 4

    offers = [item.offer for item in view.items if item.offer is not None]
    assert len(offers) == 9
    assert sum(offer.line_total_kopecks for offer in offers) == view.totals.estimated_kopecks
    assert offers[0].supplier_sku == "DEMO-001"
    assert offers[0].supplier_name == "Труба ПВХ Sinikon DN110×3,2 SN4, 3000 мм"
    assert offers[0].unit_price_kopecks == 203_800  # 2 038 ₽
    assert offers[0].line_total_kopecks == 1_630_400  # 16 304 ₽ за 8 шт.


def test_default_processing_and_payment(order):
    view = build_order_view(order)

    assert view.processing.code is ProcessingCode.matching
    assert view.processing.title == "Подбираем товары"
    assert view.processing.action is None
    assert view.processing.action_required is False
    assert [step.state for step in view.processing.steps] == [
        StepState.done,
        StepState.current,
        StepState.upcoming,
        StepState.upcoming,
        StepState.upcoming,
    ]
    matching_step = view.processing.steps[1]
    assert matching_step.note == "9 из 10"

    assert view.payment.code is PaymentCode.unpaid
    assert view.payment.title == "Не оплачен"
    assert view.invoice.available is True
    assert view.invoice.number == "DEMO-853933"
    assert view.invoice.download_url == "/api/orders/853933/invoice"
    assert view.payer.is_fictional is True


@pytest.mark.parametrize("scenario", ALL_SCENARIOS)
def test_every_scenario_is_internally_consistent(order, scenario):
    view = build_order_view(order, scenario)

    assert view.scenario is scenario
    assert len(view.items) == view.totals.total_count == 10
    assert view.totals.matched_count + view.totals.pending_count == 10
    assert view.totals.estimated_kopecks == EXPECTED_ESTIMATES[scenario]
    assert view.totals.estimated_kopecks == sum(
        item.offer.line_total_kopecks for item in view.items if item.offer is not None
    )
    for item in view.items:
        if item.offer is not None:
            assert item.status == "matched"
            assert item.offer.line_total_kopecks == item.offer.unit_price_kopecks * item.quantity
        else:
            assert item.status == "pending"
    assert view.totals.is_preliminary is (view.totals.pending_count > 0)

    states = [step.state for step in view.processing.steps]
    if scenario is ProcessingCode.completed:
        assert states == [StepState.done] * 5
    else:
        assert states.count(StepState.current) == 1
    assert view.invoice.available is (scenario is not ProcessingCode.received)
    if view.invoice.available:
        assert view.invoice.download_url == "/api/orders/853933/invoice"
    else:
        assert view.invoice.download_url is None


def test_received_scenario_has_no_invoice_and_no_payment(order):
    view = build_order_view(order, ProcessingCode.received)

    assert all(item.status == "pending" and item.offer is None for item in view.items)
    assert view.totals.estimated_kopecks == 0
    assert view.totals.matched_count == 0
    assert view.totals.pending_quantity == 106
    assert "не рассчитана" in view.totals.note
    assert view.payment.code is PaymentCode.not_issued
    assert view.payment.title == "Счёт не выставлен"
    assert view.invoice.available is False
    assert view.processing.action is None
    assert view.processing.steps[0].state is StepState.current


def test_clarification_asks_buyer_for_decision(order):
    view = build_order_view(order, ProcessingCode.clarification)

    assert view.processing.title == "Нужно ваше уточнение"
    assert view.processing.action_required is True
    action = view.processing.action
    assert action is not None
    assert action.primary is not None
    assert action.primary.action == "approve_substitution"
    assert action.primary.target_scenario == "offer_ready"
    assert f"1{NBSP}240{NBSP}₽" in action.description
    assert f"4{NBSP}960{NBSP}₽" in action.description
    assert "DEMO-010" in action.description
    # Действие покупателя — часть шага «Подбор товаров»
    assert view.processing.steps[1].state is StepState.current
    assert view.processing.steps[1].note == "Нужно уточнение"
    pending_item = next(item for item in view.items if item.id == 10)
    assert pending_item.status == "pending"


def test_offer_ready_final_total_and_payment_action(order):
    view = build_order_view(order, ProcessingCode.offer_ready)

    assert view.processing.title == "Предложение готово"
    assert view.totals.is_preliminary is False
    assert "окончательный" in view.totals.note
    assert all(item.status == "matched" for item in view.items)
    demo_item = next(item for item in view.items if item.id == 10)
    assert demo_item.offer is not None
    assert demo_item.offer.supplier_sku == "DEMO-010"
    assert demo_item.offer.line_total_kopecks == 496_000
    assert view.payment.code is PaymentCode.unpaid
    assert view.processing.action is not None
    assert view.processing.action.primary is not None
    assert view.processing.action.primary.action == "download_invoice"
    assert view.processing.steps[2].state is StepState.current
    assert view.processing.steps[1].note == "10 из 10"


@pytest.mark.parametrize("scenario", [ProcessingCode.shipping, ProcessingCode.completed])
def test_paid_scenarios(order, scenario):
    view = build_order_view(order, scenario)

    assert view.payment.code is PaymentCode.paid
    assert view.payment.title == "Оплачен"
    assert view.processing.action is None
    assert view.totals.is_preliminary is False
    assert view.invoice.available is True


def test_list_scenarios_marks_default():
    scenarios = list_scenarios(load_order())

    assert [entry.code for entry in scenarios] == ALL_SCENARIOS
    defaults = [entry.code for entry in scenarios if entry.is_default]
    assert defaults == [ProcessingCode.matching]
    assert all(entry.title and entry.description for entry in scenarios)
