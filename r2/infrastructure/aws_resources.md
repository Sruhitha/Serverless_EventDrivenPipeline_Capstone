# R2 AWS resource notes

## Required resources

- VPC: `cloudorder-r2-vpc`
- Subnets:
  - app subnet: `10.0.1.0/24`
  - db subnet: `10.0.2.0/24`
- Security groups:
  - `cloudorder-lambda-sg`
  - `cloudorder-rds-sg`
- RDS MySQL instance: `cloudorder-r2-db`
- Secrets Manager secret: `cloudorder/r2/mysql`
- SQS queue: `cloudorder-checkout-queue`
- SQS DLQ: `cloudorder-checkout-dlq`
- Lambda functions:
  - `cloudorder-submit-checkout`
  - `cloudorder-checkout-worker`
  - `cloudorder-checkout-status`
- API Gateway HTTP API: `cloudorder-r2-api`
- CloudWatch log groups and metrics
- Billing budget: `CloudOrder-R2-Budget`

## Minimal network rule

- Allow MySQL port 3306 from the lambda security group to the RDS security group.
- Do not allow public access to the database.
- Avoid NAT Gateway unless a required service integration forces it.

## Queue rule

- Use standard SQS with DLQ.
- Visibility timeout should be at least 6x the worker Lambda timeout.
- Start with worker Lambda timeout 15s and SQS visibility timeout 90s.
- Start with reserved concurrency of 5.

## Tagging

Apply these tags to the resources:

- Project = CloudOrder
- Environment = Research
- Architecture = Serverless
- Experiment = R2

## Cleanup

After the experiment, remove:

- RDS instance and snapshots
a- Lambda functions
- API Gateway
- SQS queues
- CloudWatch log groups if no longer needed
- Unused security groups and VPC resources
