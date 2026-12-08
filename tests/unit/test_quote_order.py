"""Testes do caso de uso com fakes (sem FastAPI, sem banco)."""

from __future__ import annotations

import pytest

from testing_strategy.application.quote_order import QuoteOrder, QuoteOrderInput
from testing_strategy.domain.errors import CouponNotFoundError, InvalidCouponError
from testing_strategy.domain.pricing import Coupon
from testing_strategy.infrastructure.adapters import InMemoryCouponRepository

from ..conftest import FakeClock

pytestmark = pytest.mark.unit


def _use_case(coupons: list[Coupon] | None = None) -> QuoteOrder:
    return QuoteOrder(InMemoryCouponRepository(coupons or []), FakeClock())


def test_use_case_without_coupon() -> None:
    quote = _use_case().execute(QuoteOrderInput(subtotal_cents=10_000))
    assert quote.total_cents == 11_990


def test_use_case_finds_coupon_case_insensitively() -> None:
    use_case = _use_case([Coupon("BEMVINDA10", percent_off=10, min_subtotal_cents=5_000)])
    quote = use_case.execute(QuoteOrderInput(10_000, " bemvinda10 "))
    assert quote.coupon_code == "BEMVINDA10"
    assert quote.discount_cents == 1_000


def test_use_case_unknown_coupon_raises() -> None:
    with pytest.raises(CouponNotFoundError):
        _use_case().execute(QuoteOrderInput(10_000, "NAOEXISTE"))


def test_use_case_rejects_non_positive_subtotal() -> None:
    with pytest.raises(InvalidCouponError):
        _use_case().execute(QuoteOrderInput(0))
