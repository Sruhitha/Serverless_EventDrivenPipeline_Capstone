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

TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "cloudorder-r2")
table = boto3.resource("dynamodb").Table(TABLE_NAME)


def update_checkout_event(event_id, status, error_message=None, processing_started_at=None, completed_at=None):
    values = {":status": status}
    names = {"#status": "status"}
    expression = "SET #status = :status"
    if error_message is not None:
        values[":error_message"] = error_message
        expression += ", error_message = :error_message"
    if processing_started_at is not None:
        values[":processing_started_at"] = processing_started_at
        expression += ", processing_started_at = :processing_started_at"
    if completed_at is not None:
        values[":completed_at"] = completed_at
        expression += ", completed_at = :completed_at"
    table.update_item(
        Key={"PK": f"EVENT#{event_id}", "SK": "META"},
        UpdateExpression=expression,
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
    )


def process_event(message):
    event_id = message["event_id"]
    user_id = message["user_id"]
    payment_method = message.get("payment_method", "cash")
    cart_snapshot = message.get("cart_snapshot") or []
    if not cart_snapshot:
        raise ValueError(f"Cart snapshot is empty for event_id={event_id}")

    processing_started_at = datetime.now(timezone.utc).isoformat()
    try:
        table.update_item(
            Key={"PK": f"EVENT#{event_id}", "SK": "META"},
            UpdateExpression="SET #status = :processing, processing_started_at = :started",
            ConditionExpression="#status = :queued OR #status = :failed",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={":processing": "processing", ":queued": "queued", ":failed": "failed", ":started": processing_started_at},
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            logger.info("Event already claimed or completed: %s", event_id)
            return {"status": "duplicate", "event_id": event_id}
        raise

    total_amount = sum(Decimal(str(item["quantity"])) * Decimal(str(item["unit_price"])) for item in cart_snapshot)
    order_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    transact_items = [
        {
            "Put": {
                "TableName": TABLE_NAME,
                "Item": {
                    "PK": {"S": f"ORDER#{order_id}"},
                    "SK": {"S": "META"},
                    "entity_type": {"S": "order"},
                    "order_id": {"S": order_id},
                    "user_id": {"N": str(user_id)},
                    "total_amount": {"N": str(total_amount)},
                    "status": {"S": "paid"},
                    "created_at": {"S": created_at},
                },
                "ConditionExpression": "attribute_not_exists(PK)",
            }
        },
        {
            "Put": {
                "TableName": TABLE_NAME,
                "Item": {
                    "PK": {"S": f"EVENT#{event_id}"},
                    "SK": {"S": "ORDER"},
                    "entity_type": {"S": "checkout_order"},
                    "order_id": {"S": order_id},
                },
            }
        },
        {
            "Put": {
                "TableName": TABLE_NAME,
                "Item": {
                    "PK": {"S": f"ORDER#{order_id}"},
                    "SK": {"S": "PAYMENT"},
                    "entity_type": {"S": "payment"},
                    "amount": {"N": str(total_amount)},
                    "payment_method": {"S": payment_method},
                    "status": {"S": "success"},
                },
            }
        },
        {
            "Update": {
                "TableName": TABLE_NAME,
                "Key": {"PK": {"S": f"EVENT#{event_id}"}, "SK": {"S": "META"}},
                "UpdateExpression": "SET #status = :completed, completed_at = :completed_at, order_id = :order_id",
                "ExpressionAttributeNames": {"#status": "status"},
                "ExpressionAttributeValues": {":completed": {"S": "completed"}, ":completed_at": {"S": created_at}, ":order_id": {"S": order_id}},
                "ConditionExpression": "#status = :processing",
            }
        },
    ]
    for index, item in enumerate(cart_snapshot):
        transact_items.insert(index + 1, {"Put": {"TableName": TABLE_NAME, "Item": {
            "PK": {"S": f"ORDER#{order_id}"},
            "SK": {"S": f"ITEM#{index + 1}"},
            "entity_type": {"S": "order_item"},
            "product_id": {"N": str(item["product_id"])},
            "quantity": {"N": str(item["quantity"])},
            "unit_price": {"N": str(Decimal(str(item["unit_price"])))},
        }}})

    boto3.client("dynamodb").transact_write_items(TransactItems=transact_items)
    return {"status": "completed", "event_id": event_id, "order_id": order_id}


def lambda_handler(event, context):
    try:
        records = event.get("Records", [])
        if not records:
            return {"statusCode": 200, "body": json.dumps({"message": "No records"})}

        for record in records:
            body = record.get("body")
            message = json.loads(body) if isinstance(body, str) else body
            try:
                process_event(message)
            except Exception as exc:
                logger.exception("Checkout worker failed for event %s", message.get("event_id"))
                if message.get("event_id"):
                    update_checkout_event(message["event_id"], "failed", error_message=str(exc))
                raise

        return {"statusCode": 200, "body": json.dumps({"message": "Checkout events processed"})}
    except Exception as exc:  # pragma: no cover - runtime safeguard
        logger.exception("checkout_worker failed")
        raise
