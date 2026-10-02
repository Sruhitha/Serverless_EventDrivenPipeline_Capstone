# R2 DynamoDB checkout load tests

This harness is isolated from the R1 Locust workload. It sends every checkout through API Gateway:

```text
Locust -> API Gateway -> Submit Lambda -> SQS -> Worker Lambda -> DynamoDB
```

## Current deployment assumptions

- `R2_BASE_URL` is required and must be the deployed API Gateway base URL.
- The default checkout route is `POST /checkout`; override it with `R2_CHECKOUT_PATH` if API Gateway uses a different route.
- The request contains `user_id`, `payment_method`, and `cart_snapshot`.
- Locust generates one unique user ID per virtual user.
- Each virtual user submits exactly one checkout and never retries the POST.
- No status route is currently committed or confirmed. Acceptance tests are supported now; completion latency is unavailable until a status route is deployed and supplied through `R2_STATUS_PATH_TEMPLATE`.

## Install

From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Validate the fixture:

```powershell
python prepare_test_data.py
```

## Smoke test

Set the API Gateway URL; do not hardcode it in this repository:

```powershell
$env:R2_BASE_URL="https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com"
```

Run one user with no load ramp:

```powershell
locust -f locustfile.py --headless -u 1 -r 1 -t 15s --csv results/R2_smoke
```

The existing `results/R2_smoke_*.csv` files are preserved as initial functional-validation evidence. Formal experiment output belongs in `raw-data/`.

Confirm:

- HTTP 202 is returned.
- The response contains an `event_id`.
- DynamoDB contains an event item.
- SQS and the Worker Lambda process the event.
- The resulting event reaches `completed` through an independently verified status mechanism, if one is deployed.

Do not call the workload benchmark-ready until the API route, payload, and completion-verification approach have been confirmed.

## Completion polling

After deploying a status API route, configure it explicitly:

```powershell
$env:R2_STATUS_PATH_TEMPLATE="/checkout-status/{event_id}"
$env:R2_POLL_INTERVAL_SECONDS="2"
$env:R2_COMPLETION_TIMEOUT_SECONDS="60"
```

The harness then records acceptance latency separately from submission-to-`completed` latency. Without this variable, it performs acceptance testing only and does not invent a status route.

## Load runs

Run two independent runs for each target, using a new CSV prefix every time:

```powershell
locust -f locustfile.py --headless -u 24  -r 4  -t 5m --csv raw-data/R2_24users_run1
locust -f locustfile.py --headless -u 24  -r 4  -t 5m --csv raw-data/R2_24users_run2
locust -f locustfile.py --headless -u 50  -r 5  -t 5m --csv raw-data/R2_50users_run1
locust -f locustfile.py --headless -u 50  -r 5  -t 5m --csv raw-data/R2_50users_run2
locust -f locustfile.py --headless -u 100 -r 10 -t 5m --csv raw-data/R2_100users_run1
locust -f locustfile.py --headless -u 100 -r 10 -t 5m --csv raw-data/R2_100users_run2
```

`-u` controls virtual users and `-r` controls spawn rate. The `--csv` prefixes keep each run's statistics independent. Do not overwrite R1 output. Collect matching AWS telemetry in `resource-data/`.

## Metrics

Acceptance metrics come from `POST /checkout acceptance`. Completion metrics come from status polling only when configured. Record:

- acceptance P50/P95/P99
- completion P50/P95/P99 when available
- throughput
- HTTP failures
- status failures/timeouts
- SQS queue depth and oldest message age
- Lambda duration/errors/throttles
- DynamoDB throttles and consumed capacity

No load tests or AWS changes are performed by repository setup.
