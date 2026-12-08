"""E2E: fluxo completo HTTP com validação de entrada e erros de domínio."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from testing_strategy.domain.pricing import Coupon
from testing_strategy.infrastructure.adapters import InMemoryCouponRepository

from ..conftest import NOW, FakeClock

pytestmark = pytest.mark.e2e


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_full_flow_with_valid_coupon(client: TestClient) -> None:
    response = client.post(
        "/quotes", json={"subtotal_cents": 25_000, "coupon_code": "BEMVINDA10"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["discount_cents"] == 2_500
    assert body["shipping_cents"] == 0
    assert body["total_cents"] == 22_500


def test_flow_without_coupon_pays_shipping(client: TestClient) -> None:
    response = client.post("/quotes", json={"subtotal_cents": 10_000})
    assert response.status_code == 200
    assert response.json()["shipping_cents"] == 1_990
    assert response.json()["total_cents"] == 11_990


def test_invalid_payload_is_422(client: TestClient) -> None:
    response = client.post("/quotes", json={"subtotal_cents": 0})
    assert response.status_code == 422


def test_unknown_coupon_is_404(client: TestClient) -> None:
    response = client.post("/quotes", json={"subtotal_cents": 10_000, "coupon_code": "X"})
    assert response.status_code == 404


def test_expired_coupon_is_400(
    client: TestClient, repository: InMemoryCouponRepository
) -> None:
    repository.add(
        Coupon("VENCIDO", percent_off=10, expires_at=NOW.replace(year=2025))
    )
    response = client.post(
        "/quotes", json={"subtotal_cents": 10_000, "coupon_code": "VENCIDO"}
    )
    assert response.status_code == 400
    assert response.json()["error"] == "CouponExpiredError"


def test_clock_advance_expires_coupon(
    client: TestClient,
    repository: InMemoryCouponRepository,
    clock: FakeClock,
) -> None:
    repository.add(Coupon("LOGO", percent_off=10, expires_at=NOW.replace(month=7, day=1)))
    assert client.post("/quotes", json={"subtotal_cents": 10_000, "coupon_code": "LOGO"}).status_code == 200
    clock.advance(days=40)
    assert client.post("/quotes", json={"subtotal_cents": 10_000, "coupon_code": "LOGO"}).status_code == 400
