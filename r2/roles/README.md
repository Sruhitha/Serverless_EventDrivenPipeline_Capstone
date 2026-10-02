# R2 IAM roles

This folder contains the trust policies for the two Lambda execution roles used by the core R2 architecture.

## Roles

- `cloudorder-submit-lambda-role`
- `cloudorder-worker-lambda-role`

Authoritative files:

- `submit_lambda_role.json` and `submit_lambda_policy.json`
- `worker_lambda_role.json` and `worker_lambda_policy.json`

The optional status handler is retained in `r2/lambdas/checkout_status.py`, but it is not required for the first two-Lambda deployment.

## Attachment guidance

Attach the managed policies:

- `AWSLambdaBasicExecutionRole`
- `AWSLambdaSQSQueueExecutionRole` for the worker role

Then attach custom inline policies for:

- DynamoDB access to `cloudorder-r2`
- SQS send/receive/delete on the CloudOrder queue

## Minimal role design

- Checkout Lambda: logs + DynamoDB PutItem + SQS send
- Worker Lambda: logs + DynamoDB read/write/transaction + SQS receive/delete

Do not attach `AdministratorAccess`.
