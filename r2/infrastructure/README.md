# R2 AWS Infrastructure

Planned resources, in the user's requested build order:

1. DynamoDB on-demand table `cloudorder-r2`
2. SQS queue `cloudorder-r2-queue` and DLQ `cloudorder-r2-dlq`
3. IAM roles and policies
4. Checkout Lambda `cloudorder-submit-checkout`
5. Worker Lambda `cloudorder-checkout-worker`
6. SQS event source mapping
7. API Gateway HTTP API
8. CloudWatch logs and metrics

No VPC, subnets, security groups, RDS, DB subnet group, or Secrets Manager secret are required by the core DynamoDB implementation. Keep the original MySQL application as the R1 baseline.

The core deployment has two Lambdas. `checkout_status.py` is optional follow-up functionality.

Cost controls:

- Use small development resources.
- Run Locust locally.
- Do not use Lambda Provisioned Concurrency initially.
- Set reserved concurrency limits.
- Set short CloudWatch log retention.
- Avoid VPC and NAT Gateway resources for the core R2 path.
- Tag resources with `Project`, `Experiment`, and `Environment`.
- Delete the stack after the experiment.

No infrastructure template is present yet. Create and verify the resources incrementally rather than deploying the whole stack before functional checks.

Create the table with:

```powershell
aws dynamodb create-table --cli-input-json file://r2/infrastructure/dynamodb-table-definition.json --region ap-south-1
```
