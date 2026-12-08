"""Portas do domínio de preços."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from ..domain.pricing import Coupon


class CouponRepository(Protocol):
    """Busca de cupom por código."""

    def find_by_code(self, code: str) -> Coupon | None: ...


class Clock(Protocol):
    """Relógio injetável para testar validade."""

    def now(self) -> datetime: ...
