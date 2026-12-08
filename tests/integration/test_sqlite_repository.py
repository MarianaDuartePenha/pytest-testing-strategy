"""Teste de integração: repositório SQLite real, SQL parametrizado."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from testing_strategy.domain.pricing import Coupon
from testing_strategy.infrastructure.adapters import SQLiteCouponRepository

pytestmark = pytest.mark.integration


def test_round_trip_coupon() -> None:
    repo = SQLiteCouponRepository(":memory:")
    try:
        expires = datetime(2027, 1, 1, tzinfo=UTC)
        repo.add(Coupon("VIP20", percent_off=20, min_subtotal_cents=15_000, expires_at=expires))
        found = repo.find_by_code("vip20")
        assert found is not None
        assert found.percent_off == 20
        assert found.min_subtotal_cents == 15_000
        assert found.expires_at == expires
        assert found.active is True
    finally:
        repo.close()


def test_missing_coupon_returns_none() -> None:
    repo = SQLiteCouponRepository(":memory:")
    try:
        assert repo.find_by_code("NADA") is None
    finally:
        repo.close()


def test_upsert_updates_existing_code() -> None:
    repo = SQLiteCouponRepository(":memory:")
    try:
        repo.add(Coupon("X", percent_off=10))
        repo.add(Coupon("X", percent_off=25, active=False))
        found = repo.find_by_code("X")
        assert found is not None
        assert found.percent_off == 25
        assert found.active is False
    finally:
        repo.close()


def test_sql_injection_attempt_is_treated_as_literal() -> None:
    repo = SQLiteCouponRepository(":memory:")
    try:
        repo.add(Coupon("SAFE", percent_off=5))
        assert repo.find_by_code("' OR 1=1 --") is None
        assert repo.find_by_code("SAFE") is not None
    finally:
        repo.close()
