# Locust Benchmark Summary

## Experiment structure

The completed traditional experiment is **R1**:

```text
R1 = Traditional FastAPI + MySQL baseline
     R1-A: checkout-only workload
     R1-B: mixed e-commerce workload

R2 = AWS API Gateway + Lambda + SQS + RDS MySQL
     next phase
```

R1 is complete. No additional traditional repetitions are required.

## R1-A: Checkout-only workload

Endpoint:

```text
POST /api/v1/commerce/checkout/{user_id}
```

Payload:

```json
{"payment_method": "cash"}
```

Each virtual user received a dedicated user and cart containing one product with quantity `1`. After checkout, Locust verified the order, payment, and cleared cart.

### Results

#### 10 users

| Run | Checkout average | Checkout P95 | Failures |
|---:|---:|---:|---:|
| 1 | 266 ms | 320 ms | 0% |
| 2 | 112 ms | 170 ms | 0% |
| 3 | 117 ms | 160 ms | 0% |

#### 25 users

| Run | Checkout average | Checkout P95 | Failures |
|---:|---:|---:|---:|
| 1 | 327 ms | 670 ms | 0% |
| 2 | 324 ms | 770 ms | 0% |
| 3 | 400 ms | 890 ms | 0% |

#### 50 users

The 50-user level reached the degradation stop condition. Observed behavior included incomplete checkout execution, `Cart is empty` responses, connection resets, order/payment verification failures, and diagnostic response times reaching approximately 62 seconds. The 100-user level was not required.

## R1-B: Mixed workload

The mixed workload used [load-tests/mixed_locustfile.py](../load-tests/mixed_locustfile.py) and performed:

```text
GET products
GET cart
POST cart item
GET orders
POST checkout
GET payments
```

After checkout deletes the cart row, a later `GET cart` returning `404 Cart not found` is treated as a valid empty-cart state.

### 25 users

Clean fixed run:

```text
Requests: 583
Failures: 0
Checkout requests: 92
Checkout P95: 500 ms
Aggregated P95: 520 ms
```

The resource-captured companion run is stored as `O2_resource_25users_run1`; it contains infrastructure samples but fewer completed cycles and should not replace the clean fixed run as the primary result.

### 50 users

The 30-second run completed too few checkout cycles, so a 90-second diagnostic was used to characterize degradation:

```text
Requests: 101
Failures: 0 in the direct diagnostic run
Checkout cycles: 7
GET products response time: approximately 74–75 seconds
```

The resource-captured companion run recorded 173 requests and 9 failures, with response times reaching approximately 62 seconds. Failures included connection resets, HTTP 500 responses, and timed-out checkout/cart operations. Together these runs show severe mixed-workload degradation at 50 users; they should not be presented as a clean steady-state capacity result.

## Resource and diagnostic data

Resource CSVs are stored in `experiments/resource-data/` and include:

- Machine CPU and memory
- Network bytes
- Locust process memory
- MySQL connected/running threads
- MySQL questions, commits, and rollbacks
- SQLAlchemy pool size, checked-in connections, checked-out connections, and overflow

The pool-size diagnostic used `pool_size=50`, `max_overflow=10`, `pool_timeout=30`, and `pool_recycle=3600`. It is separate from R1 and is not included in the traditional baseline tables.

## R1 conclusion

The traditional synchronous FastAPI–MySQL architecture remained reliable through 25 concurrent users in the measured checkout-only and mixed workloads. At 50 users, it entered a degradation region characterized by sharply increased latency, incomplete execution, connection failures, and verification inconsistencies. CPU and memory did not show corresponding saturation. R1 is the frozen control case for the next architecture.

## R2 next phase

R2 will evaluate:

```text
API Gateway -> Submit Lambda -> SQS -> Worker Lambda -> RDS MySQL
```

R2 must measure both API acceptance latency and end-to-end completion latency. It should also capture SQS queue depth/message age, Lambda duration/errors/throttles, RDS connections, and AWS cost. R2 results must be kept separate from R1 and from the checkout-only versus mixed-workload tables.

## Metric definitions

Locust response time is the elapsed time from sending an HTTP request until the complete response is received. It includes application processing, database work, serialization, and network time.

Average response time:

$$
\text{Average} =
\frac{\sum \text{response times}}{\text{number of requests}}
$$

P50 is the median response time. P95 is the value below which approximately 95% of requests completed. P99 shows the near-worst-case tail. Requests per second is approximately:

$$
\text{RPS} =
\frac{\text{completed requests}}{\text{measurement duration in seconds}}
$$

A failure is an unsuccessful HTTP response, connection failure, explicit Locust failure, or failed consistency verification.