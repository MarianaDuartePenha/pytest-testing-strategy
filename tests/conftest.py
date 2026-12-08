"""Fixtures compartilhadas: relógio fake, fábrica de cupom e cliente HTTP."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from testing_strategy.domain.pricing import Coupon
from testing_strategy.infrastructure.adapters import InMemoryCouponRepository
from testing_strategy.interfaces.api import create_app

NOW = datetime(2026, 6, 1, 12, 0, 0, tzinfo=UTC)


class FakeClock:
    def __init__(self, now: datetime = NOW) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now

    def advance(self, **kwargs: float) -> None:
        self._now = self._now + timedelta(**kwargs)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def coupon() -> Coupon:
    return Coupon("BEMVINDA10", percent_off=10, min_subtotal_cents=5_000)


@pytest.fixture
def repository(coupon: Coupon) -> InMemoryCouponRepository:
    return InMemoryCouponRepository([coupon])


@pytest.fixture
def client(repository: InMemoryCouponRepository, clock: FakeClock) -> Iterator[TestClient]:
    app = create_app(repository, clock)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
