# Locust O1 Checkout Benchmark Summary

## Overview

The project uses Locust to benchmark the checkout API:

```text
POST /api/v1/commerce/checkout/{user_id}
```

The checkout payload was:

```json
{
  "payment_method": "cash"
}
```

The mixed workload was not started.

## How the test worked

Before each run, `load-tests/prepare_test_data.py` created or refreshed:

- One benchmark user per virtual user
- One cart per benchmark user
- One product in each cart
- Quantity `1`

Example:

```text
User 1 -> Cart 1 -> Product 1 -> Qty 1
User 2 -> Cart 2 -> Product 1 -> Qty 1
```

Then `load-tests/locustfile.py` assigned one fixture to each Locust virtual user.

Each virtual user performed:

1. One checkout request
2. Verification that the order exists
3. Verification that the payment exists
4. Verification that the cart is empty or deleted

Only the request named `checkout` is used as the primary O1 latency metric. Verification requests are reported separately.

## Commands executed

### Install Locust

```powershell
& .\backend\.venv\Scripts\python.exe -m pip install "locust==2.32.10"
```

Verification:

```powershell
& .\backend\.venv\Scripts\locust.exe --version
```

Output:

```text
locust 2.32.10
```

### Compile benchmark scripts

```powershell
& .\backend\.venv\Scripts\python.exe -m py_compile `
  .\load-tests\locustfile.py `
  .\load-tests\prepare_test_data.py
```

### Start FastAPI

```powershell
Set-Location .\backend\src
& ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Prepare one test user

```powershell
& .\backend\.venv\Scripts\python.exe `
  .\load-tests\prepare_test_data.py `
  --users 1
```

### Run one-user validation

```powershell
& .\backend\.venv\Scripts\locust.exe `
  -f .\load-tests\locustfile.py `
  --headless `
  --users 1 `
  --spawn-rate 1 `
  --run-time 5s `
  --host http://127.0.0.1:8000 `
  --csv .\experiments\raw-data\O1_1user_run1 `
  --only-summary
```

Result:

```text
Checkout: 1 request
Failures: 0
Checkout response time: approximately 33 ms
```

### Run five-user validation

```powershell
& .\backend\.venv\Scripts\python.exe `
  .\load-tests\prepare_test_data.py `
  --users 5

& .\backend\.venv\Scripts\locust.exe `
  -f .\load-tests\locustfile.py `
  --headless `
  --users 5 `
  --spawn-rate 5 `
  --run-time 8s `
  --host http://127.0.0.1:8000 `
  --csv .\experiments\raw-data\O1_5users_run1 `
  --only-summary
```

Result:

```text
Checkout P50: approximately 140 ms
Checkout P95: approximately 160 ms
Failures: 0
```

### Run official user levels

```powershell
& .\backend\.venv\Scripts\python.exe `
  .\experiments\run_o1_experiment.py `
  --levels 10 `
  --runs 3
```

```powershell
& .\backend\.venv\Scripts\python.exe `
  .\experiments\run_o1_experiment.py `
  --levels 25 `
  --runs 3
```

```powershell
& .\backend\.venv\Scripts\python.exe `
  .\experiments\run_o1_experiment.py `
  --levels 50 `
  --runs 3
```

The runner automatically:

1. Prepared fresh carts
2. Started Locust
3. Ran the configured workload
4. Saved Locust CSV files
5. Captured resource samples
6. Saved run metadata
7. Stopped after the first failed repetition

## Official experimental conditions

Defined in `experiments/O1_CONDITIONS.md`:

- Same application version
- Same database and schema
- Same product/cart structure
- Same checkout payload
- Same machine
- Same Locust file
- Spawn rate equal to target user count
- 30-second duration
- Three repetitions per level
- No frontend server or unrelated workload
- Fresh carts before every run

The runner also records a SHA-256 source hash in each result metadata file so runs can be compared safely.

## Actual results

### 10 users

All three runs completed successfully.

| Run | Checkout average | Checkout P95 | Failures |
|---:|---:|---:|---:|
| 1 | 266 ms | 320 ms | 0% |
| 2 | 112 ms | 170 ms | 0% |
| 3 | 117 ms | 160 ms | 0% |

### 25 users

All three runs completed successfully.

| Run | Checkout average | Checkout P95 | Failures |
|---:|---:|---:|---:|
| 1 | 327 ms | 670 ms | 0% |
| 2 | 324 ms | 770 ms | 0% |
| 3 | 400 ms | 890 ms | 0% |

This shows increasing latency, but no request failures yet.

### 50 users

The 50-user level entered a degradation region.

The first 30-second run completed only 27 of 50 checkout requests before the run ended.

The second run produced:

```text
50 checkout requests
22 failures
44% checkout failure rate
```

Most failures were:

```text
Cart is empty
```

A separate 90-second diagnostic run produced:

```text
Checkout failures: 5.66%
Maximum response time: approximately 62 seconds
Connection resets
Order/payment verification failures
Cart verification failures
```

Therefore, 50 users currently represents a failure/degradation region. The 100-user test was not run.

## How Locust calculated the metrics

### Response time

For each request, Locust measures the elapsed time from sending the HTTP request until the complete HTTP response is received.

For example:

```text
Request starts: 10:00:00.000
Response received: 10:00:00.120
Response time: 120 ms
```

The checkout response time includes:

- Network request time
- FastAPI routing
- SQLAlchemy queries
- MySQL transaction
- Order creation
- Payment creation
- Cart deletion
- Response serialization
- Network response time

### Average response time

Locust calculates:

$$
\text{Average} =
\frac{\sum \text{response times}}{\text{number of requests}}
$$

For response times of 100 ms, 200 ms, and 300 ms:

$$
\frac{100 + 200 + 300}{3} = 200\text{ ms}
$$

### P50

P50 is the median response time. Approximately half of requests completed faster than P50, and half completed slower.

### P95

P95 is the response time below which approximately 95% of requests completed. Approximately 5% of requests were slower than P95.

P95 is useful because average latency can hide slow requests.

### P99

P99 represents near-worst-case latency. Approximately 99% of requests completed within this time.

### Requests per second

Locust calculates throughput approximately as:

$$
\text{RPS} =
\frac{\text{completed requests}}{\text{measurement duration in seconds}}
$$

Checkout RPS is calculated separately from verification-request RPS.

### Failures

A request is counted as failed when:

- The HTTP status is unsuccessful
- The Locust task explicitly marks it as failed
- A verification check detects inconsistent data
- The connection fails or times out

Examples from the 50-user diagnostic:

- `400 Cart is empty`
- HTTP 500 responses
- Connection resets
- Order not found during verification
- Payment not found during verification
- Cart still containing items

## Resource monitoring

The experiment runner writes resource data under:

```text
experiments/resource-data/
```

It captures:

- Machine CPU percentage
- Machine memory percentage
- Network bytes sent and received
- Locust process memory
- MySQL connected threads
- MySQL running threads
- MySQL questions
- MySQL commits
- MySQL rollbacks

At 25 users, sampled machine CPU stayed approximately between 7% and 21%, memory stayed around 77% to 78%, and MySQL `Threads_running` was generally `2`.

The current monitor captures machine-level FastAPI-host resources and MySQL status. It does not yet separate FastAPI process CPU from the rest of the machine.

## Interpretation

The 1-user and 5-user tests proved that the benchmark harness worked.

The 10-user and 25-user runs are valid experimental results with zero failures.

The 50-user runs show that the application begins degrading substantially. However, the 50-user 30-second repetitions were not all complete, so they should be documented as degradation evidence rather than treated as a clean steady-state latency comparison.

The next research step is analyzing the 50-user bottleneck before running 100 users. The mixed workload should remain disabled until the checkout benchmark is understood.
