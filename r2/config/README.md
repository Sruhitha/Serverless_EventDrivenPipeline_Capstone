# R2 JSON configuration

All tracked R2 JSON configuration is centralized here:

- `checkout_event.example.json`: SQS event contract example
- `dynamodb-table-definition.json`: on-demand DynamoDB table definition
- `iam-policies.json`: aggregate IAM policy reference
- `submit_lambda_role.json` and `submit_lambda_policy.json`: Submit Lambda trust and permissions
- `worker_lambda_role.json` and `worker_lambda_policy.json`: Worker Lambda trust and permissions
- `role-policy-map.json`: role-to-policy mapping
- `custom-inline-policies.json`: supporting inline policy definitions
- `status_lambda_role.json`: optional status Lambda trust policy
- `test_config.json`: Locust cart and timing configuration

Lambda source remains together under `r2/lambdas/`. Generated deployment ZIPs belong under `r2/packages/` and are ignored by Git.
