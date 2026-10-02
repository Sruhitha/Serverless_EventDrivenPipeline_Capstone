# R2 AWS resource notes

## Required resources

- DynamoDB table: `cloudorder-r2`
- SQS queue: `cloudorder-checkout-queue`
- SQS DLQ: `cloudorder-checkout-dlq`
- Lambda functions:
  - `cloudorder-submit-checkout`
  - `cloudorder-checkout-worker`
- API Gateway HTTP API: `cloudorder-r2-api`
- CloudWatch log groups and metrics
- Billing budget: `CloudOrder-R2-Budget`

## DynamoDB table configuration

- Billing mode: `PAY_PER_REQUEST`
- Partition key: `PK` (String)
- Sort key: `SK` (String)
- Point-in-time recovery: disabled initially to control cost
- Deletion protection: disabled for the research lifecycle

The two Lambdas do not require VPC attachment because they use DynamoDB and SQS. Do not create subnets, security groups, NAT Gateway, or VPC endpoints for the core path.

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

- DynamoDB table
- Lambda functions
- API Gateway
- SQS queues
- CloudWatch log groups if no longer needed
