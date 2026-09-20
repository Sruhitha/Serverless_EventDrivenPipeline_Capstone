"""O2 mixed e-commerce workload for the traditional baseline."""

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


class MixedWorkloadUser(HttpUser):
    wait_time = between(0.1, 0.3)

    def on_start(self) -> None:
        self.fixture = next_fixture(load_fixtures())

    @task
    def ecommerce_flow(self) -> None:
        user_id = self.fixture["user_id"]
        product_id = self.fixture["product_id"]

        self.client.get("/api/v1/products/", name="mixed get products")
        with self.client.get(
            f"/api/v1/commerce/cart/{user_id}",
            name="mixed get cart",
            catch_response=True,
        ) as cart_response:
            if cart_response.status_code in (200, 404):
                cart_response.success()
            else:
                cart_response.failure(f"cart returned {cart_response.status_code}")
                raise StopUser()

        requests = [
            (
                "POST",
                f"/api/v1/commerce/cart/{user_id}/items",
                {"product_id": product_id, "quantity": 1},
                "mixed add cart item",
            ),
            ("GET", f"/api/v1/commerce/orders/{user_id}", None, "mixed get orders"),
        ]

        for method, path, payload, name in requests:
            response = self.client.request(method, path, json=payload, name=name)
            if response.status_code not in (200, 201):
                raise RuntimeError(f"{name} returned {response.status_code}: {response.text[:200]}")

        with self.client.post(
            f"/api/v1/commerce/checkout/{user_id}",
            json={"payment_method": "cash"},
            name="mixed checkout",
            catch_response=True,
        ) as checkout:
            if checkout.status_code not in (200, 201):
                checkout.failure(f"checkout returned {checkout.status_code}: {checkout.text[:200]}")
                raise StopUser()

        payment_response = self.client.get(
            f"/api/v1/commerce/payments/{user_id}",
            name="mixed get payments",
        )
        if payment_response.status_code != 200:
            raise RuntimeError(
                f"mixed get payments returned {payment_response.status_code}: "
                f"{payment_response.text[:200]}"
            )
