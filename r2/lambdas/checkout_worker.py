import json
import logging
from datetime import datetime, timezone

import boto3
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

SECRET_NAME = "cloudorder/r2/mysql"


def get_db_secret():
    client = boto3.client("secretsmanager")
    response = client.get_secret_value(SecretId=SECRET_NAME)
    return json.loads(response["SecretString"])


def get_db_connection():
    secret = get_db_secret()
    return pymysql.connect(
        host=secret["host"],
        user=secret["username"],
        password=secret["password"],
        database=secret["database"],
        port=int(secret.get("port", 3306)),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def update_checkout_event(db_conn, event_id, status, error_message=None, processing_started_at=None, completed_at=None):
    with db_conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE checkout_events
            SET status = %s,
                error_message = %s,
                processing_started_at = COALESCE(%s, processing_started_at),
                completed_at = %s
            WHERE event_id = %s
            """,
            (
                status,
                error_message,
                processing_started_at,
                completed_at,
                event_id,
            ),
        )
    db_conn.commit()


def create_order_and_payment(db_conn, user_id, cart_snapshot, payment_method):
    total_amount = sum(float(item["quantity"]) * float(item["unit_price"]) for item in cart_snapshot)

    with db_conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO orders (user_id, total_amount, status, created_at, updated_at) VALUES (%s, %s, %s, NOW(), NOW())",
            (user_id, total_amount, "paid"),
        )
        order_id = cursor.lastrowid

        for item in cart_snapshot:
            cursor.execute(
                """
                INSERT INTO order_items (order_id, product_id, quantity, unit_price, created_at)
                VALUES (%s, %s, %s, %s, NOW())
                """,
                (order_id, item["product_id"], item["quantity"], item["unit_price"]),
            )

        cursor.execute(
            """
            INSERT INTO payments (order_id, amount, payment_method, status, created_at, updated_at)
            VALUES (%s, %s, %s, %s, NOW(), NOW())
            """,
            (order_id, total_amount, payment_method, "success"),
        )

    db_conn.commit()
    return order_id


def clear_cart(db_conn, user_id):
    with db_conn.cursor() as cursor:
        cursor.execute(
            "DELETE ci FROM cart_items ci JOIN carts c ON c.id = ci.cart_id WHERE c.user_id = %s",
            (user_id,),
        )
        cursor.execute("DELETE FROM carts WHERE user_id = %s", (user_id,))
    db_conn.commit()


def process_event(db_conn, message):
    event_id = message["event_id"]
    user_id = message["user_id"]
    payment_method = message.get("payment_method", "cash")

    with db_conn.cursor() as cursor:
        cursor.execute(
            "SELECT status FROM checkout_events WHERE event_id = %s LIMIT 1",
            (event_id,),
        )
        row = cursor.fetchone()

    if row and row["status"] == "completed":
        logger.info("Duplicate completed event ignored: %s", event_id)
        return {"status": "duplicate", "event_id": event_id}

    cart_snapshot = message.get("cart_snapshot") or []
    if not cart_snapshot:
        raise ValueError(f"Cart snapshot is empty for event_id={event_id}")

    processing_started_at = datetime.now(timezone.utc).isoformat()
    with db_conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE checkout_events
            SET status = %s, processing_started_at = %s
            WHERE event_id = %s AND status = %s
            """,
            ("processing", processing_started_at, event_id, "queued"),
        )
        claimed = cursor.rowcount == 1
    db_conn.commit()

    if not claimed:
        logger.info("Event already claimed or completed: %s", event_id)
        return {"status": "duplicate", "event_id": event_id}

    create_order_and_payment(db_conn, user_id, cart_snapshot, payment_method)
    clear_cart(db_conn, user_id)

    completed_at = datetime.now(timezone.utc).isoformat()
    update_checkout_event(db_conn, event_id, "completed", completed_at=completed_at)
    return {"status": "completed", "event_id": event_id}


def lambda_handler(event, context):
    try:
        records = event.get("Records", [])
        if not records:
            return {"statusCode": 200, "body": json.dumps({"message": "No records"})}

        db_conn = get_db_connection()
        try:
            for record in records:
                body = record.get("body")
                if isinstance(body, str):
                    message = json.loads(body)
                else:
                    message = body

                try:
                    process_event(db_conn, message)
                except Exception as exc:
                    logger.exception("Checkout worker failed for event %s", message.get("event_id"))
                    event_id = message.get("event_id")
                    if event_id:
                        update_checkout_event(
                            db_conn,
                            event_id,
                            "failed",
                            error_message=str(exc),
                        )
                    raise
        finally:
            db_conn.close()

        return {"statusCode": 200, "body": json.dumps({"message": "Checkout events processed"})}
    except Exception as exc:  # pragma: no cover - runtime safeguard
        logger.exception("checkout_worker failed")
        raise
