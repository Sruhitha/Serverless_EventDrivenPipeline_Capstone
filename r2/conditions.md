# R2 Experiment Conditions

## Architecture

```text
API Gateway -> Submit Lambda -> SQS -> Checkout Worker Lambda -> RDS MySQL
```

## Comparable workloads

R2 should reproduce the R1 workload profiles where semantics allow:

- Checkout-only workload
- Mixed workload: products, cart, add item, orders, checkout, payments
- Target levels: 25 and 50 users
- Same product/cart fixture structure
- Same checkout payload: `{"payment_method": "cash"}`

## Required measurements

### Acceptance path

```text
Locust submission -> API Gateway -> Submit Lambda -> 202 response
```

### Completion path

```text
Submission timestamp -> order/payment completed and cart cleared
```

Also capture:

- P50, P95, and P99
- Throughput and failures
- SQS queue depth and message age
- Lambda duration, errors, throttles, and cold starts where available
- RDS connections and database errors
- AWS cost estimate

## Correctness requirements

Every event must have an `event_id`. The worker must be idempotent so SQS retries cannot create duplicate orders or payments. A `checkout_events` row must expose `queued`, `processing`, `completed`, or `failed` status.

## Fairness limitation

R1 used local MySQL and R2 is planned for AWS RDS MySQL. This deployment difference must be reported as an experimental condition. A stronger comparison uses equivalent RDS database conditions for both architectures, but the existing R1 local results must remain unchanged.
