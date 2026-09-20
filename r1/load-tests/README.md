# Checkout benchmark

This directory contains the checkout-only workload for O1. Test data is prepared before each run so every virtual user owns a separate cart.

## Setup

From the repository root, install the backend dependencies:

```powershell
& .\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
```

Verify Locust:

```powershell
& .\backend\.venv\Scripts\locust.exe --version
```

Start the API from `backend/src` in another terminal:

```powershell
Set-Location .\backend\src
& ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

## Prepare fixtures

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 1
```

The script creates or refreshes users named `benchmark_checkout_####@example.test`, one cart item per user, and writes the generated manifest to `r1/load-tests/test_users.json`. The manifest is ignored by Git.

## Run O1

One user:

```powershell
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\locustfile.py --headless --users 1 --spawn-rate 1 --run-time 5s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O1_1user_run1 --only-summary
```

Five users:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\load-tests\prepare_test_data.py --users 5
& .\backend\.venv\Scripts\locust.exe -f .\r1\load-tests\locustfile.py --headless --users 5 --spawn-rate 5 --run-time 8s --host http://127.0.0.1:8000 --csv .\r1\experiments\raw-data\O1_5users_run1 --only-summary
```

Each Locust user performs one checkout and then verifies the order, payment, and cleared cart. The primary metric is the request named `checkout`; verification requests are reported separately.

## Controlled official runs

The official conditions are documented in [r1/experiments/O1_CONDITIONS.md](../experiments/O1_CONDITIONS.md). Start the backend, confirm no other heavy workload is running, and then run the matrix from the repository root:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 10 25 50 --runs 3
```

Add `100` only after reviewing the 50-user results:

```powershell
& .\backend\.venv\Scripts\python.exe .\r1\experiments\run_o1_experiment.py --levels 100 --runs 3
```

The runner prepares fresh carts before every repetition, invokes checkout-only Locust, records raw CSV files, samples machine/MySQL resources, and stops at the first failed run. Do not edit application code or benchmark settings between repetitions.

## Progression

Repeat each level with fresh fixtures and a new CSV prefix:

`1, 5, 10, 25, 50, 100, 250`

Stop increasing when errors or latency increase sharply. Keep every raw CSV under `r1/experiments/raw-data/`; generated benchmark output is ignored by Git.
