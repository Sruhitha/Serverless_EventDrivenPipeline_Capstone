import json
import logging
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

QUEUE_URL = os.getenv("CHECKOUT_QUEUE_URL")
TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "cloudorder-r2")
ddb = boto3.resource("dynamodb")
table = ddb.Table(TABLE_NAME)


def create_checkout_event(event_id, user_id, payment_method, cart_snapshot, created_at):
    stored_snapshot = [
        {
            **item,
            "unit_price": Decimal(str(item["unit_price"])),
        }
        for item in cart_snapshot
    ]
    item = {
        "PK": f"EVENT#{event_id}",
        "SK": "META",
        "entity_type": "checkout_event",
        "event_id": event_id,
        "user_id": user_id,
        "status": "queued",
        "payment_method": payment_method,
        "cart_snapshot": stored_snapshot,
        "created_at": created_at,
    }

    try:
        table.put_item(Item=item, ConditionExpression="attribute_not_exists(PK)")
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise ValueError("event_id already exists") from exc
        raise


def publish_sqs_message(event_id, user_id, payment_method, cart_snapshot, created_at):
    if not QUEUE_URL:
        raise ValueError("CHECKOUT_QUEUE_URL must be configured with the cloudorder-r2-queue URL")

    payload = {
        "event_id": event_id,
        "user_id": user_id,
        "payment_method": payment_method,
        "cart_snapshot": cart_snapshot,
        "created_at": created_at,
    }

    boto3.client("sqs").send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(payload),
    )


def parse_cart_snapshot(payload):
    cart_snapshot = payload.get("cart_snapshot") or []
    if not cart_snapshot:
        raise ValueError("cart_snapshot must contain at least one item")

    normalized = []
    for item in cart_snapshot:
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        unit_price = item.get("unit_price")
        if product_id is None or str(product_id) == "" or type(quantity) is not int or quantity <= 0 or unit_price is None:
            raise ValueError("Each cart item requires product_id, positive integer quantity, and unit_price")
        normalized.append({
            "product_id": str(product_id),
            "quantity": quantity,
            "unit_price": float(unit_price),
        })
    return normalized


def create_event_and_publish(user_id, payment_method, cart_snapshot):
    event_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    create_checkout_event(event_id, user_id, payment_method, cart_snapshot, created_at)
    publish_sqs_message(event_id, user_id, payment_method, cart_snapshot, created_at)
    return event_id


def lambda_handler(event, context):
    try:
        body = event.get("body")
        if isinstance(body, str):
            payload = json.loads(body)
        else:
            payload = event

        user_id = payload.get("user_id")
        payment_method = payload.get("payment_method", "cash")

        if user_id is None or str(user_id) == "":
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "user_id is required"}),
            }

        user_id = str(user_id)
        cart_snapshot = parse_cart_snapshot(payload)
        event_id = create_event_and_publish(user_id, payment_method, cart_snapshot)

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