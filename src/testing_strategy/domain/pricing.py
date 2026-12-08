"""Regras de preço e cupom do e-commerce loja_01 (domínio puro)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .errors import (
    CouponExpiredError,
    CouponInactiveError,
    CouponMinimumNotMetError,
    InvalidCouponError,
)

FREE_SHIPPING_THRESHOLD_CENTS = 20_000
SHIPPING_FEE_CENTS = 1_990


@dataclass(frozen=True, slots=True)
class Coupon:
    """Cupom percentual com validade e valor mínimo."""

    code: str
    percent_off: int
    min_subtotal_cents: int = 0
    expires_at: datetime | None = None
    active: bool = True

    def __post_init__(self) -> None:
        normalized = self.code.strip().upper()
        if not normalized or len(normalized) > 40:
            raise InvalidCouponError("código do cupom inválido")
        if not 1 <= self.percent_off <= 100:
            raise InvalidCouponError("percent_off deve estar entre 1 e 100")
        if self.min_subtotal_cents < 0:
            raise InvalidCouponError("min_subtotal_cents não pode ser negativo")
        object.__setattr__(self, "code", normalized)

    def validate(self, subtotal_cents: int, now: datetime) -> None:
        """Levanta erro de domínio se o cupom não puder ser aplicado."""
        if subtotal_cents <= 0:
            raise InvalidCouponError("subtotal deve ser positivo")
        if not self.active:
            raise CouponInactiveError(f"cupom {self.code} está inativo")
        if self.expires_at is not None and now >= self.expires_at:
            raise CouponExpiredError(f"cupom {self.code} expirou")
        if subtotal_cents < self.min_subtotal_cents:
            raise CouponMinimumNotMetError(
                f"cupom {self.code} exige mínimo de {self.min_subtotal_cents} centavos"
            )


@dataclass(frozen=True, slots=True)
class Quote:
    """Resultado do cálculo: subtotal, desconto, frete e total."""

    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    total_cents: int
    free_shipping: bool
    coupon_code: str | None


def discount_cents_for(coupon: Coupon, subtotal_cents: int, now: datetime) -> int:
    """Desconto em centavos, arredondado para baixo, nunca maior que o subtotal."""
    coupon.validate(subtotal_cents, now)
    discount = subtotal_cents * coupon.percent_off // 100
    return min(discount, subtotal_cents)


def shipping_cents_for(total_after_discount_cents: int) -> int:
    """Frete grátis a partir do limite; abaixo disso, taxa fixa."""
    if total_after_discount_cents < 0:
        raise InvalidCouponError("total após desconto não pode ser negativo")
    if total_after_discount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return SHIPPING_FEE_CENTS


def quote_order(
    *,
    subtotal_cents: int,
    coupon: Coupon | None,
    now: datetime,
) -> Quote:
    """Calcula o pedido: desconto, frete e total, nessa ordem."""
    if subtotal_cents <= 0:
        raise InvalidCouponError("subtotal deve ser positivo")

    discount = discount_cents_for(coupon, subtotal_cents, now) if coupon else 0
    after_discount = subtotal_cents - discount
    shipping = shipping_cents_for(after_discount)

    return Quote(
        subtotal_cents=subtotal_cents,
        discount_cents=discount,
        shipping_cents=shipping,
        total_cents=after_discount + shipping,
        free_shipping=shipping == 0,
        coupon_code=coupon.code if coupon else None,
    )
