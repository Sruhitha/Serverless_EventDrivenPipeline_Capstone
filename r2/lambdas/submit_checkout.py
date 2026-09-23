import json
import logging
import os
import uuid
from datetime import datetime, timezone

import importlib
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

SECRET_NAME = os.getenv("DB_SECRET_NAME", "cloudorder/r2/mysql")
QUEUE_URL = os.getenv("CHECKOUT_QUEUE_URL", "cloudorder-checkout-queue")


def get_boto3():
    return importlib.import_module("boto3")


def get_db_secret():
    client = get_boto3().client("secretsmanager")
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


def get_cart_snapshot(db_conn, user_id):
    with db_conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT ci.product_id, ci.quantity, ci.price_at_time
            FROM cart_items ci
            JOIN carts c ON c.id = ci.cart_id
            WHERE c.user_id = %s
            ORDER BY ci.id ASC
            """,
            (user_id,),
        )
        rows = cursor.fetchall()

    if not rows:
        raise ValueError("Cart is empty")

    return [
        {
            "product_id": row["product_id"],
            "quantity": row["quantity"],
            "unit_price": float(row["price_at_time"]),
        }
        for row in rows
    ]


def create_checkout_event(db_conn, user_id, payment_method, cart_snapshot):
    event_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with db_conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO checkout_events
            (event_id, user_id, status, payment_method, created_at, processing_started_at, completed_at, error_message)
            VALUES (%s, %s, %s, %s, %s, NULL, NULL, NULL)
            """,
            (event_id, user_id, "queued", payment_method, created_at),
        )
    db_conn.commit()

    return event_id, created_at


def publish_sqs_message(event_id, user_id, payment_method, cart_snapshot, created_at):
    if not QUEUE_URL or QUEUE_URL == "cloudorder-checkout-queue":
        raise ValueError("CHECKOUT_QUEUE_URL must be configured")

    payload = {
        "event_id": event_id,
        "user_id": user_id,
        "payment_method": payment_method,
        "cart_snapshot": cart_snapshot,
        "created_at": created_at,
    }

    client = get_boto3().client("sqs")
    client.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(payload),
    )
    return payload


def lambda_handler(event, context):
    try:
        body = event.get("body")
        if isinstance(body, str):
            payload = json.loads(body)
        else:
            payload = event

        user_id = payload.get("user_id")
        payment_method = payload.get("payment_method", "cash")

        if user_id is None:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "user_id is required"}),
            }

        db_conn = get_db_connection()
        try:
            cart_snapshot = get_cart_snapshot(db_conn, user_id)
            event_id, created_at = create_checkout_event(db_conn, user_id, payment_method, cart_snapshot)
            publish_sqs_message(event_id, user_id, payment_method, cart_snapshot, created_at)
        except Exception:
            db_conn.rollback()
            raise
        finally:
            db_conn.close()

        return {
            "statusCode": 202,
            "body": json.dumps({
                "event_id": event_id,
                "status": "queued",
                "message": "Checkout accepted and queued for processing",
            }),
        }
    except Exception as exc:  # pragma: no cover - runtime safeguard
        logger.exception("submit_checkout failed")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(exc)}),
        }