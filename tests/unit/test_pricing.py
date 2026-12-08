"""Testes unitários do domínio puro: parametrize e casos de borda."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from testing_strategy.domain.errors import (
    CouponExpiredError,
    CouponInactiveError,
    CouponMinimumNotMetError,
    InvalidCouponError,
)
from testing_strategy.domain.pricing import (
    Coupon,
    discount_cents_for,
    quote_order,
    shipping_cents_for,
)

pytestmark = pytest.mark.unit
NOW = datetime(2026, 6, 1, 12, 0, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("subtotal", "percent", "expected"),
    [
        (10_000, 10, 1_000),
        (10_000, 100, 10_000),
        (9_999, 10, 999),
        (5_000, 1, 50),
    ],
)
def test_discount_is_floor_percent(subtotal: int, percent: int, expected: int) -> None:
    coupon = Coupon(f"C{percent}", percent_off=percent)
    assert discount_cents_for(coupon, subtotal, NOW) == expected


def test_discount_never_exceeds_subtotal() -> None:
    coupon = Coupon("TUDO", percent_off=100)
    assert discount_cents_for(coupon, 12_345, NOW) == 12_345


def test_coupon_code_is_normalized() -> None:
    assert Coupon("  bemvinda10 ", percent_off=10).code == "BEMVINDA10"


@pytest.mark.parametrize(
    ("code", "percent", "minimum"),
    [("", 10, 0), ("X" * 41, 10, 0), ("OK", 0, 0), ("OK", 101, 0), ("OK", 10, -1)],
)
def test_invalid_coupon_is_rejected(code: str, percent: int, minimum: int) -> None:
    with pytest.raises(InvalidCouponError):
        Coupon(code, percent_off=percent, min_subtotal_cents=minimum)


def test_expired_coupon_raises() -> None:
    coupon = Coupon("VELHO", percent_off=10, expires_at=NOW - timedelta(seconds=1))
    with pytest.raises(CouponExpiredError):
        discount_cents_for(coupon, 10_000, NOW)


def test_inactive_coupon_raises() -> None:
    coupon = Coupon("OFF", percent_off=10, active=False)
    with pytest.raises(CouponInactiveError):
        discount_cents_for(coupon, 10_000, NOW)


def test_minimum_not_met_raises() -> None:
    coupon = Coupon("MIN", percent_off=10, min_subtotal_cents=5_000)
    with pytest.raises(CouponMinimumNotMetError):
        discount_cents_for(coupon, 4_999, NOW)


def test_validate_rejects_non_positive_subtotal() -> None:
    with pytest.raises(InvalidCouponError):
        discount_cents_for(Coupon("OK", percent_off=10), 0, NOW)


@pytest.mark.parametrize(
    ("after_discount", "expected"),
    [(0, 1_990), (19_999, 1_990), (20_000, 0), (50_000, 0)],
)
def test_shipping_threshold(after_discount: int, expected: int) -> None:
    assert shipping_cents_for(after_discount) == expected


def test_negative_total_is_rejected() -> None:
    with pytest.raises(InvalidCouponError):
        shipping_cents_for(-1)


def test_quote_without_coupon_below_free_shipping() -> None:
    quote = quote_order(subtotal_cents=10_000, coupon=None, now=NOW)
    assert quote.discount_cents == 0
    assert quote.shipping_cents == 1_990
    assert quote.total_cents == 11_990
    assert quote.free_shipping is False
    assert quote.coupon_code is None


def test_quote_with_coupon_reaching_free_shipping() -> None:
    coupon = Coupon("DEZ", percent_off=10)
    quote = quote_order(subtotal_cents=25_000, coupon=coupon, now=NOW)
    assert quote.discount_cents == 2_500
    assert quote.shipping_cents == 0
    assert quote.total_cents == 22_500
    assert quote.free_shipping is True
    assert quote.coupon_code == "DEZ"


def test_quote_rejects_non_positive_subtotal() -> None:
    with pytest.raises(InvalidCouponError):
        quote_order(subtotal_cents=0, coupon=None, now=NOW)
