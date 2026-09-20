# Locust Benchmark Summary

## Research structure

```text
R1 = Traditional FastAPI + MySQL
     R1-A: checkout-only workload
     R1-B: mixed e-commerce workload

R2 = AWS API Gateway + Lambda + SQS + RDS MySQL
     next phase
```

R1 is complete. No additional traditional repetitions are required.

## R1 environment and fixed metadata

- Operating system: Windows 10
- Python: 3.10.11
- Locust: 2.32.10
- API host: `http://127.0.0.1:8000`
- API server: one Uvicorn process, `main:app`
- Database: local MySQL through SQLAlchemy and PyMySQL
- Baseline pool: `pool_pre_ping=True` with SQLAlchemy defaults
- Fixture: one dedicated benchmark user/cart per virtual user
- Fixture cart: one product, quantity `1`
- Checkout payload: `{"payment_method": "cash"}`
- Generated fixture manifest: `r1/load-tests/test_users.json` (ignored by Git)

## Commands actually used

### Install dependencies and Locust

```powershell
& .\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
& .\backend\.venv\Scripts\locust.exe --version
```

The verified Locust version was:

```text
locust 2.32.10
```

### Validate Python files

```powershell
& .\backend\.venv\Scripts\python.exe -m py_compile `
     .\r1\load-tests\locustfile.py `
     .\r1\load-tests\mixed_locustfile.py `
     .\r1\load-tests\prepare_test_data.py `
     .\r1\experiments\run_o1_experiment.py
```

### Start the traditional API

Run this in a separate terminal from the repository root:

```powershell
Set-Location .\backend\src
& ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Prepare dedicated test data

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 25
```

For each run, the `--users` value was changed to match the Locust user count. The script refreshed carts before every test.

### R1-A checkout-only validation commands

One user:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 1
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\locustfile.py --headless --users 1 --spawn-rate 1 --run-time 5s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O1_1user_run1 --only-summary
```

Five users:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 5
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\locustfile.py --headless --users 5 --spawn-rate 5 --run-time 8s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O1_5users_run1 --only-summary
```

### R1-A controlled checkout runs

The automated runner prepared fixtures, executed Locust, captured resource data, and wrote run metadata:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 10 --runs 3
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 25 --runs 3
```

The 50-user baseline diagnostics were run with fresh fixtures and the checkout-only Locust file. The separate pool validation used:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 50 --runs 1 --duration 90 --prefix O1_poolsize50 --locustfile .\r1\load-tests\locustfile.py
```

The runner supports `--duration`, `--prefix`, and `--locustfile`; those options keep baseline, diagnostic, and future workload artifacts separate.

### R1-B mixed workload commands

The mixed workload used [load-tests/mixed_locustfile.py](../load-tests/mixed_locustfile.py):

```text
GET products -> GET cart -> POST cart item -> GET orders -> POST checkout -> GET payments
```

The clean 25-user run was:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 25
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\mixed_locustfile.py --headless --users 25 --spawn-rate 25 --run-time 30s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O2_25users_run1_fixed --only-summary
```

The 50-user mixed diagnostic was:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 50
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\mixed_locustfile.py --headless --users 50 --spawn-rate 50 --run-time 90s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O2_50users_run90 --only-summary
```

The resource-captured mixed runs used the shared runner:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 25 --runs 1 --duration 30 --prefix O2_resource --locustfile .\r1\load-tests\mixed_locustfile.py
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 50 --runs 1 --duration 90 --prefix O2_resource --locustfile .\r1\load-tests\mixed_locustfile.py
```

## R1-A results: checkout-only

| Users | Runs | Result |
|---:|---:|---|
| 10 | 3 | 0% failures; checkout P95 160–320 ms |
| 25 | 3 | 0% failures; checkout P95 670–890 ms |
| 50 | diagnostics | Degradation, failures, and response times up to approximately 62 seconds |

## R1-B results: mixed workload

### 25 users

Primary clean run:

```text
Requests: 583
Failures: 0
Checkout requests: 92
Checkout P95: 500 ms
Aggregated P95: 520 ms
```

### 50 users

The 30-second run completed too few checkout cycles, so the 90-second diagnostic characterized the degradation:

```text
Direct diagnostic: 101 requests, 0 failures, 7 checkout cycles
GET products response time: approximately 74–75 seconds
```

The resource-captured companion run recorded 173 requests and 9 failures, with response times reaching approximately 62 seconds. It observed connection resets, HTTP 500 responses, and timed-out cart/checkout operations.

## Output files and metadata

Locust creates four CSV types for each prefix in `r1/experiments/raw-data/`:

- `*_stats.csv`: aggregate request counts, failures, averages, percentiles, and RPS
- `*_stats_history.csv`: time-series request statistics
- `*_failures.csv`: failure type and occurrence count
- `*_exceptions.csv`: Locust exception details

The shared runner also writes:

- `r1/experiments/resource-data/*.csv`: CPU, memory, network, MySQL, and SQLAlchemy pool samples
- `r1/experiments/results/*.json`: user count, duration, spawn rate, payload, platform, source hash, exit code, and resource-file path

## R1 conclusion

The traditional synchronous FastAPI–MySQL architecture remained reliable through 25 concurrent users in the measured workloads. At 50 users, it entered a degradation region characterized by sharply increased latency, incomplete execution, connection failures, and verification inconsistencies without corresponding CPU or memory saturation. R1 is the frozen control case.

## R2 measurement requirements

R2 will evaluate:

```text
API Gateway -> Submit Lambda -> SQS -> Worker Lambda -> RDS MySQL
```

R2 must measure separately:

1. API acceptance latency: request submission to `202 Accepted`.
2. End-to-end completion latency: submission to completed order, payment, and cleared cart.

R2 should also capture SQS queue depth/message age, Lambda duration/errors/throttles, RDS connections, and AWS cost. R2 output must remain separate from R1 and from checkout-only versus mixed-workload results.