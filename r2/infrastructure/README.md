# R2 AWS Infrastructure

Planned resources, in the user's requested build order:

1. VPC `10.0.0.0/16`
2. Two public and two private subnets across two Availability Zones
3. `cloudorder-lambda-sg` and `cloudorder-rds-sg`
4. RDS DB subnet group and MySQL instance in private subnets
5. Secrets Manager secret `cloudorder/r2/mysql`
6. SQS queue `cloudorder-checkout-queue` and DLQ
7. IAM roles and policies
8. Checkout Lambda `cloudorder-checkout`
9. Worker Lambda `cloudorder-worker`
10. SQS event source mapping
11. API Gateway HTTP API
12. CloudWatch logs and metrics

The core deployment has two Lambdas. `checkout_status.py` is optional follow-up functionality.

Cost controls:

- Use small development resources.
- Run Locust locally.
- Do not use Lambda Provisioned Concurrency initially.
- Set reserved concurrency limits.
- Set short CloudWatch log retention.
- Avoid unnecessary NAT Gateway resources.
- Tag resources with `Project`, `Experiment`, and `Environment`.
- Delete the stack after the experiment.

## Security group rule

Allow inbound MySQL/TCP 3306 on `cloudorder-rds-sg` from `cloudorder-lambda-sg` only. Do not expose RDS publicly.

No infrastructure template is present yet. Create and verify the resources incrementally rather than deploying the whole stack before functional checks.
