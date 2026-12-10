# tests/test_api.py
import pytest
from fastapi.testclient import TestClient

from orderlab.api import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


@pytest.fixture
def client_with_order(client):
    r = client.post("/orders", json={"price": 10000, "quantity": 2})
    assert r.status_code == 201
    return client


# --- 정상 시나리오 ---------------------------------------------------------
def test_create_and_get(client):
    r = client.post("/orders", json={"price": 10000, "quantity": 2})
    assert r.status_code == 201
    assert r.json() == {"id": 1, "subtotal": 20000}

    g = client.get("/orders/1")
    assert g.status_code == 200
    assert g.json() == {"id": 1, "subtotal": 20000}


def test_order_ids_increase(client_with_order):
    r = client_with_order.post("/orders", json={"price": 500, "quantity": 3})
    assert r.status_code == 201
    assert r.json() == {"id": 2, "subtotal": 1500}


def test_zero_price_allowed(client):
    r = client.post("/orders", json={"price": 0, "quantity": 1})
    assert r.status_code == 201
    assert r.json()["subtotal"] == 0


def test_state_is_isolated_between_tests(client):
    # 앞 테스트에서 만든 주문이 새 app 에는 없어야 한다
    assert client.get("/orders/1").status_code == 404


# --- 오류 시나리오 ---------------------------------------------------------
@pytest.mark.parametrize(
    "payload",
    [
        {"price": 100, "quantity": 0},  # 수량 0
        {"price": -1, "quantity": 1},  # 음수 가격
        {"price": 100},  # 필드 누락
        {"price": "abc", "quantity": 1},  # 타입 오류
    ],
)
def test_invalid_order(client, payload):
    response = client.post("/orders", json=payload)
    assert response.status_code == 422


def test_not_found(client):
    response = client.get("/orders/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}
