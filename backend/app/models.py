"""Схемы ответа API. Поля отдаются в camelCase — так же, как в исходном order.json."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class ProcessingCode(str, Enum):
    """Статусы обработки заявки глазами покупателя."""

    received = "received"
    matching = "matching"
    clarification = "clarification"
    offer_ready = "offer_ready"
    shipping = "shipping"
    completed = "completed"


class PaymentCode(str, Enum):
    """Статусы оплаты — отдельная шкала, не связанная с этапами обработки."""

    not_issued = "not_issued"
    unpaid = "unpaid"
    paid = "paid"


class StepState(str, Enum):
    done = "done"
    current = "current"
    upcoming = "upcoming"


class Step(ApiModel):
    key: str
    label: str
    state: StepState
    note: str | None = None


class ActionButton(ApiModel):
    label: str
    action: str
    target_scenario: str | None = None


class Action(ApiModel):
    title: str
    description: str
    primary: ActionButton | None = None
    secondary_text: str | None = None


class Processing(ApiModel):
    code: ProcessingCode
    title: str
    summary: str
    next_step: str
    action_required: bool
    action: Action | None = None
    steps: list[Step]


class Payment(ApiModel):
    code: PaymentCode
    title: str
    note: str


class Offer(ApiModel):
    supplier_name: str
    supplier_sku: str
    unit_price_kopecks: int
    line_total_kopecks: int
    shipping_eta: str


class Item(ApiModel):
    id: int
    client_name: str
    quantity: int
    unit: str
    status: Literal["matched", "pending"]
    offer: Offer | None


class Totals(ApiModel):
    currency: str
    estimated_kopecks: int
    matched_count: int
    total_count: int
    pending_count: int
    pending_quantity: int
    is_preliminary: bool
    note: str


class Invoice(ApiModel):
    available: bool
    number: str | None
    filename: str | None
    download_url: str | None
    is_training: bool
    note: str


class Payer(ApiModel):
    name: str
    inn: str
    kpp: str
    address: str
    email: str
    is_fictional: bool
    note: str


class OrderView(ApiModel):
    number: str
    scenario: ProcessingCode
    processing: Processing
    payment: Payment
    totals: Totals
    items: list[Item]
    invoice: Invoice
    payer: Payer


class ScenarioInfo(ApiModel):
    code: ProcessingCode
    title: str
    description: str
    is_default: bool
