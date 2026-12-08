"""Teste de contrato: o schema OpenAPI e a resposta real precisam bater."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.contract

REQUIRED_FIELDS = {
    "subtotal_cents",
    "discount_cents",
    "shipping_cents",
    "total_cents",
    "free_shipping",
    "coupon_code",
}


def test_openapi_declares_quote_response_contract(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert "/quotes" in schema["paths"]
    post = schema["paths"]["/quotes"]["post"]
    assert "200" in post["responses"]
    ref = post["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    component = schema["components"]["schemas"][ref.rsplit("/", 1)[-1]]
    assert set(component["properties"]).issuperset(REQUIRED_FIELDS)
    assert set(component["required"]) == REQUIRED_FIELDS


def test_quote_response_matches_contract(client: TestClient) -> None:
    response = client.post("/quotes", json={"subtotal_cents": 10_000, "coupon_code": "BEMVINDA10"})
    assert response.status_code == 200
    body = response.json()
    assert set(body) == REQUIRED_FIELDS
    assert all(isinstance(body[field], int) for field in REQUIRED_FIELDS - {"coupon_code"})
    assert body["coupon_code"] == "BEMVINDA10"


def test_error_shape_is_stable(client: TestClient) -> None:
    response = client.post("/quotes", json={"subtotal_cents": 10_000, "coupon_code": "NAOEXISTE"})
    assert response.status_code == 404
    assert set(response.json()) == {"error", "detail"}
    assert response.json()["error"] == "coupon_not_found"
