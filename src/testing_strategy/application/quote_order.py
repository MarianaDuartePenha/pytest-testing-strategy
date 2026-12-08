"""Caso de uso: calcular o preço de um pedido com cupom opcional."""

from __future__ import annotations

from dataclasses import dataclass

from ..domain.errors import CouponNotFoundError, InvalidCouponError
from ..domain.pricing import Quote, quote_order
from .ports import Clock, CouponRepository


@dataclass(frozen=True, slots=True)
class QuoteOrderInput:
    subtotal_cents: int
    coupon_code: str | None = None


class QuoteOrder:
    """Orquestra repositório + relógio e devolve o preço final."""

    def __init__(self, coupons: CouponRepository, clock: Clock) -> None:
        self._coupons = coupons
        self._clock = clock

    def execute(self, request: QuoteOrderInput) -> Quote:
        if request.subtotal_cents <= 0:
            raise InvalidCouponError("subtotal deve ser positivo")
        coupon = None
        if request.coupon_code:
            code = request.coupon_code.strip().upper()
            coupon = self._coupons.find_by_code(code)
            if coupon is None:
                raise CouponNotFoundError(f"cupom {code} não encontrado")
        return quote_order(
            subtotal_cents=request.subtotal_cents,
            coupon=coupon,
            now=self._clock.now(),
        )
