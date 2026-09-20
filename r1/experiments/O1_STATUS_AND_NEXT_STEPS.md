# Research Experiment Status

## R1: Traditional baseline

**Status: Complete.** No more R1 repetitions are required.

Architecture:

```text
Locust -> FastAPI -> SQLAlchemy -> MySQL
```

R1 includes two separate workloads:

### R1-A: Checkout-only

| Users | Runs | Result |
|---:|---:|---|
| 10 | 3 | 0% failures; checkout P95 160–320 ms |
| 25 | 3 | 0% failures; checkout P95 670–890 ms |
| 50 | diagnostic | Degradation, failures, and extreme tail latency |

At 50 users, the original baseline showed `Cart is empty` failures, connection resets, order/payment verification failures, and response times reaching approximately 62 seconds in the diagnostic run. The 100-user level was not run because the stop condition was already reached.

### R1-B: Mixed workload

| Users | Result |
|---:|---|
| 25 | Completed with 0 failures; clean run checkout P95 500 ms |
| 50 | Degradation; resource-captured run had 9 failures and response times up to approximately 62 seconds |

The mixed workload sequence was:

```text
GET products -> GET cart -> POST cart item -> GET orders -> POST checkout -> GET payments
```

Checkout-only and mixed-workload results must remain separate in research tables.

## Pool-size diagnostic

The `pool_size=50` run was a diagnostic variant, not a new baseline. It completed 50 checkout requests and 150 verification requests with 0 failures, but checkout P95 remained approximately 2.7–3.2 seconds. This supports pool pressure as a contributor to the original failure behavior without proving it was the only latency bottleneck.

## R1 conclusion

The traditional baseline operated reliably through 25 concurrent users for the measured workloads. At 50 users, it entered a degradation region characterized by latency growth, incomplete workload execution, connection failures, and verification inconsistencies, without corresponding CPU or memory saturation. This establishes the R1 control case for comparison with R2.

## R2: Serverless event-driven architecture

**Status: Next phase.**

Target architecture:

```text
Locust -> API Gateway -> Submit Checkout Lambda -> SQS
                                             -> Checkout Worker Lambda -> RDS MySQL
                         Status Lambda <- checkout_events
```

R2 should implement:

- RDS MySQL schema equivalent to R1
- `checkout_events` table
- Event ID and idempotency handling
- SQS retry and dead-letter queue
- `queued`, `processing`, `completed`, and `failed` states
- Checkout status endpoint
- Cart snapshot in the event payload

R2 must measure separately:

1. API acceptance latency: request submission to `202 Accepted`.
2. End-to-end completion latency: submission to completed order, payment, and cleared cart.

Comparable R2 workloads should be run at 25 and 50 users after functional validation. The same product/cart structure, payload, request pattern, and Locust measurement conventions should be used wherever the architectures allow.

The AWS deployment difference must be documented as an experimental condition. Ideally, R1 and R2 use comparable RDS database conditions; if R1 remains local MySQL, that is a limitation and must not be presented as a perfectly isolated architecture comparison.

## Deferred work

- R2 AWS infrastructure and functions
- R2 functional validation
- R2 Locust workload and cost capture
- Comparative analysis and graphs
- Mixed workload extensions beyond the completed R1 measurements