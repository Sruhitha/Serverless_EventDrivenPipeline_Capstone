# R1 Traditional Baseline Conditions

R1 evaluates the traditional synchronous architecture:

```text
Locust -> FastAPI -> SQLAlchemy -> MySQL
```

R1 is complete. No further traditional repetitions are required for this study.

## Workloads

R1 contains two separate workload profiles. Their results must remain separate in the paper.

### R1-A: Checkout-only

- Endpoint: `POST /api/v1/commerce/checkout/{user_id}`
- Payload: `{"payment_method": "cash"}`
- Each virtual user owns a dedicated prepared user and cart.
- Each user performs checkout, then verifies order, payment, and cart clearing.
- Primary metric: request named `checkout`.
- Verification requests are reported separately.

Completed levels:

| Users | Runs | Result |
|---:|---:|---|
| 1 | 1 validation | Passed |
| 5 | 1 validation | Passed |
| 10 | 3 | Passed, 0% failures |
| 25 | 3 | Passed, 0% failures |
| 50 | diagnostic runs | Degradation region reached |

The 100-user level was not required because the 50-user stop condition was reached.

### R1-B: Mixed workload

The mixed workload uses [load-tests/mixed_locustfile.py](../load-tests/mixed_locustfile.py):

```text
GET products
GET cart
POST cart item
GET orders
POST checkout
GET payments
```

The expected `404 Cart not found` after a previous checkout is treated as an empty-cart state, not a failure, because checkout deletes the cart row.

Completed levels:

| Users | Duration | Result |
|---:|---:|---|
| 25 | 30 seconds | Completed with 0 failures |
| 50 | 90-second diagnostic | Degradation region reached |

No additional R1 repetitions are required.

## Fixed conditions

The traditional baseline used:

- Original SQLAlchemy pool configuration: `pool_pre_ping=True` with default pool settings
- Same MySQL schema and seeded product data
- One product with quantity `1` per prepared cart
- Same checkout payload
- Windows local machine
- FastAPI served by one Uvicorn process on `127.0.0.1:8000`
- Locust running locally
- Fresh independent carts before each run
- No frontend load and no mixed workload during R1-A runs

The pool-size experiment using `pool_size=50` was a separate diagnostic variant. It is not part of the traditional baseline results.

## Stop rule

Testing stopped when the workload reached a meaningful degradation region: sharply increased tail latency, incomplete execution, connection failures, or data-verification failures. It was not necessary to force the system to 100 users.

## R1 outputs

- Locust raw CSV: `r1/experiments/raw-data/`
- Resource samples: `r1/experiments/resource-data/`
- Run metadata: `r1/experiments/results/`

Generated outputs are ignored by Git and should be archived with the research artifacts.

## Transition to R2

R2 is the next experiment and will evaluate an AWS serverless/event-driven architecture:

```text
API Gateway -> Lambda submitter -> SQS -> Lambda worker -> RDS MySQL
```

R2 must report API acceptance latency and end-to-end checkout completion latency separately.