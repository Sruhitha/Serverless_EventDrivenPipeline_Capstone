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
- `lambdas/`: submitter, worker, and status-function boundaries
- `load-tests/`: future R2-specific Locust workload notes

## Implementation order

1. Create a budget and billing alerts.
2. Provision small RDS MySQL, SQS, DLQ, IAM, API Gateway, and CloudWatch resources.
3. Apply the equivalent schema plus `checkout_events`.
4. Implement submit Lambda and verify `202 Accepted` plus SQS message.
5. Implement worker Lambda with idempotency and transactional persistence.
6. Implement status Lambda.
7. Run one-user and five-user functional checks.
8. Run comparable R2 workloads at 25 and 50 users.

Do not compare R2 API acceptance latency directly with R1 synchronous completion latency. Record both acceptance and end-to-end completion latency.
