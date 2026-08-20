"""Checkout-only Locust workload.

Each virtual user consumes one prepared fixture and performs exactly one checkout.
Verification requests are marked separately so checkout latency remains identifiable.
"""

import json
import threading
from pathlib import Path

from locust import HttpUser, between, task
from locust.exception import StopUser


FIXTURE_PATH = Path(__file__).resolve().parent / "test_users.json"
_FIXTURE_LOCK = threading.Lock()
_NEXT_FIXTURE = 0


def load_fixtures() -> list[dict]:
    if not FIXTURE_PATH.exists():
        raise RuntimeError("Missing test_users.json. Run prepare_test_data.py first.")
    fixtures = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    if not fixtures:
        raise RuntimeError("test_users.json is empty. Prepare at least one user.")
    return fixtures


def next_fixture(fixtures: list[dict]) -> dict:
    global _NEXT_FIXTURE
    with _FIXTURE_LOCK:
        if _NEXT_FIXTURE >= len(fixtures):
            raise StopUser()
        fixture = fixtures[_NEXT_FIXTURE]
        _NEXT_FIXTURE += 1
        return fixture


class CheckoutUser(HttpUser):
    wait_time = between(0.1, 0.3)

    def on_start(self) -> None:
        self.fixture = next_fixture(load_fixtures())

    @task
    def checkout_once(self) -> None:
        user_id = self.fixture["user_id"]
        with self.client.post(
            f"/api/v1/commerce/checkout/{user_id}",
            json={"payment_method": "cash"},
            name="checkout",
            catch_response=True,
        ) as response:
            if response.status_code not in (200, 201):
                response.failure(f"checkout returned {response.status_code}: {response.text[:200]}")
                raise StopUser()
            order = response.json()
            order_id = order.get("id")
            if not order_id:
                response.failure("checkout response did not contain order id")
                raise StopUser()

        orders = self.client.get(f"/api/v1/commerce/orders/{user_id}", name="verify orders")
        payments = self.client.get(f"/api/v1/commerce/payments/{user_id}", name="verify payments")
        with self.client.get(
            f"/api/v1/commerce/cart/{user_id}",
            name="verify cart cleared",
            catch_response=True,
        ) as cart:
            cart_cleared = cart.status_code == 404 or (
                cart.status_code == 200 and not cart.json().get("items")
            )
            if cart_cleared:
                cart.success()
            else:
                cart.failure("cart still contains items after checkout")

        if orders.status_code != 200 or not any(item.get("id") == order_id for item in orders.json()):
            raise RuntimeError("created order was not returned by orders endpoint")
        if payments.status_code != 200 or not any(item.get("order_id") == order_id for item in payments.json()):
            raise RuntimeError("created payment was not returned by payments endpoint")
        if not cart_cleared:
            raise RuntimeError("cart was not empty after checkout")

        raise StopUser()
