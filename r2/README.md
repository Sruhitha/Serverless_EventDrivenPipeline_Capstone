# R2 Serverless Event-Driven Experiment

R2 is the next architecture after the completed R1 traditional baseline.

```text
Locust -> API Gateway -> Submit Checkout Lambda -> SQS
                                             -> Checkout Worker Lambda -> RDS MySQL
                         Status Lambda <- checkout_events
```

This folder contains the R2 design and implementation boundary. AWS resources are not deployed yet.

## Structure

- `conditions.md`: R2 experimental rules and comparison requirements
- `contracts/`: event and API payload contracts
- `infrastructure/`: AWS resource plan and cost controls
- `lambdas/`: checkout submitter and worker handlers; status is optional follow-up functionality
- `load-tests/`: future R2-specific Locust workload notes

## Implementation order

1. Create a budget and billing alerts.
2. Create the VPC, two public subnets, two private subnets, and security groups.
3. Create the RDS DB subnet group, RDS MySQL, and Secrets Manager secret.
4. Create the SQS queue and DLQ.
5. Create IAM roles and policies for the two Lambdas.
6. Deploy the checkout Lambda and verify `202 Accepted` plus an SQS message.
7. Deploy the worker Lambda in the private subnets.
8. Configure the SQS event source mapping.
9. Add API Gateway and CloudWatch dashboards/alarms.
10. Run one-user and five-user functional checks.
11. Run comparable R2 workloads at 25 and 50 users.

Do not compare R2 API acceptance latency directly with R1 synchronous completion latency. Record both acceptance and end-to-end completion latency.
