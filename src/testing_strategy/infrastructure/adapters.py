"""Adaptadores de persistência e relógio."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

from ..domain.pricing import Coupon


class InMemoryCouponRepository:
    """Repositório em memória para testes de unidade e fakes."""

    def __init__(self, coupons: list[Coupon] | None = None) -> None:
        self._items = {coupon.code: coupon for coupon in coupons or []}

    def find_by_code(self, code: str) -> Coupon | None:
        return self._items.get(code.strip().upper())

    def add(self, coupon: Coupon) -> None:
        self._items[coupon.code] = coupon


class SQLiteCouponRepository:
    """Persistência real com SQL parametrizado (testes de integração)."""

    def __init__(self, path: str = ":memory:") -> None:
        self._connection = sqlite3.connect(path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS coupons (
                code TEXT PRIMARY KEY,
                percent_off INTEGER NOT NULL,
                min_subtotal_cents INTEGER NOT NULL,
                expires_at TEXT,
                active INTEGER NOT NULL
            )
            """
        )
        self._connection.commit()

    def add(self, coupon: Coupon) -> None:
        self._connection.execute(
            """
            INSERT INTO coupons (code, percent_off, min_subtotal_cents, expires_at, active)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                percent_off = excluded.percent_off,
                min_subtotal_cents = excluded.min_subtotal_cents,
                expires_at = excluded.expires_at,
                active = excluded.active
            """,
            (
                coupon.code,
                coupon.percent_off,
                coupon.min_subtotal_cents,
                coupon.expires_at.isoformat() if coupon.expires_at else None,
                int(coupon.active),
            ),
        )
        self._connection.commit()

    def find_by_code(self, code: str) -> Coupon | None:
        row = self._connection.execute(
            "SELECT * FROM coupons WHERE code = ?", (code.strip().upper(),)
        ).fetchone()
        if row is None:
            return None
        return Coupon(
            code=str(row["code"]),
            percent_off=int(row["percent_off"]),
            min_subtotal_cents=int(row["min_subtotal_cents"]),
            expires_at=(
                datetime.fromisoformat(str(row["expires_at"])) if row["expires_at"] else None
            ),
            active=bool(row["active"]),
        )

    def close(self) -> None:
        self._connection.close()


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)
