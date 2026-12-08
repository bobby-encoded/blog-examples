from dataclasses import dataclass
from datetime import date

RETURN_WINDOW_DAYS = {"changed_mind": 30, "damaged": 60, "wrong_item": 60}
RESTOCKING_FEE_PERCENT = 10


@dataclass(frozen=True)
class Item:
    price_cents: int
    shipping_cents: int = 0
    delivered_on: date | None = None
    final_sale: bool = False


@dataclass(frozen=True)
class Decision:
    accepted: bool
    refund_cents: int
    message: str


def decide_return(item: Item, today: date, reason: str) -> Decision:
    check_input(item, today, reason)
    refusal = refusal_message(item, today, reason)
    if refusal is not None:
        return Decision(accepted=False, refund_cents=0, message=refusal)
    return Decision(accepted=True, refund_cents=refund_cents(item, reason), message="accepted")


def check_input(item: Item, today: date, reason: str) -> None:
    if reason not in RETURN_WINDOW_DAYS:
        raise ValueError(f"unknown reason: {reason!r}")
    if item.price_cents < 0:
        raise ValueError("price paid is negative")
    if item.shipping_cents < 0:
        raise ValueError("shipping share is negative")
    if item.delivered_on is not None and today < item.delivered_on:
        raise ValueError("today is before the delivered date")


def refusal_message(item: Item, today: date, reason: str) -> str | None:
    if item.delivered_on is None:
        return "not delivered yet"
    if item.final_sale and reason == "changed_mind":
        return "final sale"
    if day_count(item.delivered_on, today) > return_window_days(reason):
        return "return window closed"
    return None


def day_count(delivered_on: date, today: date) -> int:
    return (today - delivered_on).days


def return_window_days(reason: str) -> int:
    return RETURN_WINDOW_DAYS[reason]


def refund_cents(item: Item, reason: str) -> int:
    if reason == "changed_mind":
        return item.price_cents - restocking_fee_cents(item.price_cents)
    return item.price_cents + item.shipping_cents


def restocking_fee_cents(price_cents: int) -> int:
    return (price_cents * RESTOCKING_FEE_PERCENT + 50) // 100
