"""Create isolated users and one ready-to-checkout cart per benchmark user."""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_SRC = PROJECT_ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SRC))

from database import CartItemORM, CartORM, ProductORM, SessionLocal, UserORM, init_db  # noqa: E402
from auth.utils import hash_password  # noqa: E402


MANIFEST_PATH = Path(__file__).resolve().parent / "test_users.json"


def prepare_users(count: int, product_id: int | None, password: str) -> list[dict]:
    init_db()
    with SessionLocal() as db:
        product = db.query(ProductORM).filter(ProductORM.id == product_id).first() if product_id else None
        product = product or db.query(ProductORM).order_by(ProductORM.id).first()
        if product is None:
            raise RuntimeError("No product exists. Start the backend once to seed products.")

        fixtures = []
        for index in range(1, count + 1):
            email = f"benchmark_checkout_{index:04d}@example.test"
            user = db.query(UserORM).filter(UserORM.email == email).first()
            if user is None:
                user = UserORM(email=email, password=hash_password(password))
                db.add(user)
                db.flush()

            cart = db.query(CartORM).filter(CartORM.user_id == user.id).first()
            if cart is None:
                cart = CartORM(user_id=user.id)
                db.add(cart)
                db.flush()

            for item in list(cart.items):
                db.delete(item)
            db.flush()
            db.add(CartItemORM(cart_id=cart.id, product_id=product.id, quantity=1, price_at_time=product.price))
            fixtures.append({"user_id": user.id, "email": email, "password": password, "cart_id": cart.id, "product_id": product.id})

        db.commit()

    MANIFEST_PATH.write_text(json.dumps(fixtures, indent=2), encoding="utf-8")
    return fixtures


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--users", type=int, default=5)
    parser.add_argument("--product-id", type=int)
    parser.add_argument("--password", default="BenchmarkOnly123!")
    args = parser.parse_args()
    if args.users < 1:
        parser.error("--users must be at least 1")

    fixtures = prepare_users(args.users, args.product_id, args.password)
    print(f"Prepared {len(fixtures)} checkout users in {MANIFEST_PATH}")
    for fixture in fixtures:
        print(f"user_id={fixture['user_id']} cart_id={fixture['cart_id']} product_id={fixture['product_id']}")


if __name__ == "__main__":
    main()
