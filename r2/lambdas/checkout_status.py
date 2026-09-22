import json
import logging
import os

import boto3
import pymysql

logger = logging.getLogger()
logger.setLevel(logging.INFO)

SECRET_NAME = os.getenv("DB_SECRET_NAME", "cloudorder/r2/mysql")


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
        autocommit=True,
    )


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

        db_conn = get_db_connection()
        try:
            with db_conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT event_id, user_id, status, payment_method, created_at, processing_started_at, completed_at, error_message
                    FROM checkout_events
                    WHERE event_id = %s
                    LIMIT 1
                    """,
                    (event_id,),
                )
                row = cursor.fetchone()
        finally:
            db_conn.close()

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
