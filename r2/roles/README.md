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

- Secrets Manager read on `cloudorder/r2/mysql`
- SQS send/receive/delete on the CloudOrder queue
- VPC networking permissions (`ec2:CreateNetworkInterface`, `ec2:DescribeNetworkInterfaces`, `ec2:DeleteNetworkInterface`)

## Minimal role design

- Checkout Lambda: logs + secret read + SQS send + VPC ENI permissions
- Worker Lambda: logs + secret read + SQS receive/delete + VPC ENI permissions

Do not attach `AdministratorAccess`.
