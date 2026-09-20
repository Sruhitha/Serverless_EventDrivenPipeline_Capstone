# R2 Load Tests

R2-specific Locust files will be added after the API Gateway and status endpoint are functional.

The workload must record two timings:

1. Acceptance latency: POST checkout to `202 Accepted`.
2. Completion latency: POST checkout to status `completed`.

The R2 workload must not reuse the R1 Locust files or overwrite R1 output prefixes. Use names such as:

```text
R2_checkout_25users_run1
R2_mixed_25users_run1
R2_checkout_50users_run1
R2_mixed_50users_run1
```
