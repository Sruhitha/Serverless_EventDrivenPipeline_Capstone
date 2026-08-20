# O1 Checkout Experiment Conditions

This protocol defines the official O1 benchmark. The mixed workload is intentionally out of scope until checkout results are complete.

## Workload

- Operation: `POST /api/v1/commerce/checkout/{user_id}`
- Payload: `{"payment_method": "cash"}`
- Each virtual user owns one dedicated prepared user and cart.
- Each virtual user performs one checkout, then verifies its order, payment, and cleared cart.
- Primary Locust metric: request name `checkout`.
- Verification requests are reported separately and are not included in checkout latency.

## Fixed conditions

Do not change these between official runs:

- Application source version and dependency versions
- MySQL database configuration and schema
- Product and cart fixture structure: one product, quantity 1 per user
- Checkout payload and endpoint
- Machine, operating-system, Python, FastAPI, Uvicorn, MySQL, and Locust versions
- Locust file and runner configuration
- Spawn rate: equal to the target user count per second
- Run duration: 30 seconds
- No frontend development server or unrelated load generator
- No code or configuration changes between repeated runs

The runner records a SHA-256 hash of tracked source/config files and a JSON snapshot of run settings. Review the hash before comparing runs.

## Official matrix

| Level | Repetitions |
|---:|---:|
| 10 users | 3 |
| 25 users | 3 |
| 50 users | 3 |
| 100 users | 3, only if the previous level remains acceptable |

Before each run, the fixture script refreshes exactly as many independent carts as the target user count. A run must not reuse a cart consumed by an earlier run.

## Stop rule

Stop increasing load when failures appear, checkout P95/P99 rises sharply, throughput stops increasing, or machine/database resources approach saturation. Record the reason in the experiment notes instead of forcing the next level.

## Outputs

- Locust raw CSV: `experiments/raw-data/O1_<users>users_run<run>`
- Resource samples: `experiments/resource-data/O1_<users>users_run<run>.csv`
- Run metadata: `experiments/results/O1_<users>users_run<run>.json`

Generated outputs are ignored by Git. Keep them locally and archive them with the paper's experiment artifacts.
