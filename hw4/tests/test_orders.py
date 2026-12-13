from uuid import UUID, uuid4

import pytest

from client import request
from order_data import ADDRESS, ITEMS, ORDER


@pytest.fixture
def created_order():
    response = request("POST", "/orders", json=ORDER)
    assert response.status_code == 201, response.text
    order_id = str(UUID(response.json()["id"]))
    yield order_id, response
    cleanup = request(
        "DELETE", f"/orders/{order_id}/remove", params={"reason": "API test cleanup"}
    )
    assert cleanup.status_code == 204, cleanup.text


def test_create_order(created_order):
    order_id, response = created_order
    assert response.headers["Location"] == f"/orders/{order_id}"
    order = response.json()
    assert order["address"] == ADDRESS
    assert order["items"] == ITEMS
    assert order["status"] == "CREATED"
    assert order["totalAmount"] == 32
    assert order["currency"] == "EUR"


def test_get_order(created_order):
    order_id, created = created_order
    response = request("GET", f"/orders/{order_id}")
    assert response.status_code == 200, response.text
    assert response.json() == created.json()


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        pytest.param({**ORDER, "items": []}, "items must be non-empty", id="empty-items"),
        pytest.param(
            {**ORDER, "items": [{**ITEMS[0], "qty": 0}]},
            "item.qty must be > 0",
            id="zero-quantity",
        ),
    ],
)
def test_create_invalid_order(payload, message):
    response = request("POST", "/orders", json=payload)
    assert response.status_code == 400, response.text
    error = response.json()
    assert error["status"] == 400
    assert error["path"] == "/orders"
    assert error["message"] == message


def test_get_missing_order():
    order_id = uuid4()
    path = f"/orders/{order_id}"
    response = request("GET", path)
    assert response.status_code == 404, response.text
    error = response.json()
    assert error["status"] == 404
    assert error["path"] == path
    assert error["message"] == f"Order not found: {order_id}"


@pytest.mark.parametrize(
    ("target", "status_code", "saved_status"),
    [
        pytest.param("PAID", 200, "PAID", id="pay"),
        pytest.param("DELIVERED", 409, "CREATED", id="skip-to-delivered"),
    ],
)
def test_change_order_status(created_order, target, status_code, saved_status):
    order_id, _ = created_order
    path = f"/orders/{order_id}/status"
    response = request("PATCH", path, json={"status": target})
    assert response.status_code == status_code, response.text
    body = response.json()
    if status_code == 200:
        assert body["id"] == order_id
        assert body["status"] == saved_status
    else:
        assert body["status"] == 409
        assert body["path"] == path
        assert body["message"]

    saved = request("GET", f"/orders/{order_id}")
    assert saved.status_code == 200, saved.text
    assert saved.json()["status"] == saved_status
