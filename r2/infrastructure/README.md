# R2 AWS Infrastructure

Planned resources:

- API Gateway HTTP API
- Submit Checkout Lambda
- Checkout Worker Lambda
- Checkout Status Lambda
- SQS checkout queue
- SQS dead-letter queue
- RDS MySQL
- IAM execution roles
- CloudWatch log groups and metrics
- AWS Budget and billing alerts

Cost controls:

- Use small development resources.
- Run Locust locally.
- Do not use Lambda Provisioned Concurrency initially.
- Set reserved concurrency limits.
- Set short CloudWatch log retention.
- Avoid unnecessary NAT Gateway resources.
- Tag resources with `Project`, `Experiment`, and `Environment`.
- Delete the stack after the experiment.

No infrastructure template is present yet. Create and verify the resources incrementally rather than deploying the whole stack before functional checks.
