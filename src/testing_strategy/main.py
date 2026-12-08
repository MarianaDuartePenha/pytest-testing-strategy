"""Composition root: app padrão com cupons de demonstração em memória."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from .domain.pricing import Coupon
from .infrastructure.adapters import InMemoryCouponRepository, SystemClock
from .interfaces.api import create_app

_DEMO_COUPONS = [
    Coupon("BEMVINDA10", percent_off=10, min_subtotal_cents=5_000),
    Coupon(
        "VIP20",
        percent_off=20,
        min_subtotal_cents=15_000,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    ),
]


def build_app() -> object:
    repository = InMemoryCouponRepository(_DEMO_COUPONS)
    return create_app(repository, SystemClock())


app = build_app()
