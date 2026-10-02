import json
import logging
import os

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "cloudorder-r2")
table = boto3.resource("dynamodb").Table(TABLE_NAME)


def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        query_params = event.get("queryStringParameters") or {}
        event_id = path_params.get("event_id") or query_params.get("event_id")

        if not event_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "event_id is required"}),
            }

        response = table.get_item(Key={"PK": f"EVENT#{event_id}", "SK": "META"})
        row = response.get("Item")

        if row is None:
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "Checkout event not found"}),
            }

        return {
            "statusCode": 200,
            "body": json.dumps({
                "event_id": row["event_id"],
                "user_id": row["user_id"],
                "status": row["status"],
                "payment_method": row["payment_method"],
                "created_at": row["created_at"],
                "processing_started_at": row["processing_started_at"],
                "completed_at": row["completed_at"],
                "error_message": row["error_message"],
            }),
        }
    except Exception as exc:  # pragma: no cover - runtime safeguard
        logger.exception("checkout_status failed")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(exc)}),
        }
