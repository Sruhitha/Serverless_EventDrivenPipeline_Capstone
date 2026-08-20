# O1 Bottleneck Analysis — 50-user degradation investigation

## Executive summary

The O1 baseline system degrades at 50 concurrent users with:

- 5.66% checkout failure rate
- 62-second maximum latency
- "Cart is empty" errors on valid carts
- Order/payment verification failures

**IMPORTANT**: This analysis presents a **strong hypothesis requiring experimental validation**, not a confirmed root cause. Machine resources are not saturated (ruling out CPU/memory/database limits), but we need proof that pool exhaustion is the actual culprit.

---

## Key observation

**Machine resources are NOT saturated:**
- CPU: 8.2–20.7%
- Memory: 74.4–75.4%
- MySQL Threads_running: 2–3

This rules out traditional resource bottlenecks and points toward an application-layer issue.

---

## Hypothesis: SQLAlchemy connection pool bottleneck

**Status: STRONG HYPOTHESIS REQUIRING EXPERIMENTAL VALIDATION**

### Why this hypothesis is reasonable

1. **Current SQLAlchemy pool configuration:**
   - `pool_size = 5` (default)
   - `max_overflow = 10` (default)
   - Total available connections: 15

2. **Checkout transaction behavior:**
   - Holds connection for entire operation (~900 ms at 50 users)
   - Multiple concurrent users could queue for connections
   - Requests in queue might timeout, acquire stale sessions, or fail

3. **Observed failure pattern:**
   - "Cart is empty" on valid carts
   - Verification inconsistencies
   - These could indicate session state problems under contention

### However, this requires evidence

**Connection pool timeout normally produces `OperationalError`, not 400 "Cart is empty."**

So while pool exhaustion is a plausible explanation, we cannot conclude it without:
1. Increasing `pool_size` and re-running the test
2. Observing whether failures decrease substantially
3. Recording actual pool utilization metrics

---

## Current configuration details

### Session management

From `backend/src/database/__init__.py`:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

This is the standard FastAPI pattern. Under high concurrency, if the pool is exhausted, requests will queue waiting for a connection.

### Checkout transaction

From `backend/src/routers/commerce.py`:

```python
@router.post("/checkout/{user_id}", response_model=OrderRead)
async def checkout(user_id: int, payload: CheckoutPayload, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    # ... many operations (create order, create payment, delete cart, commit) ...
    db.commit()
```

The entire transaction holds the connection from first query to final commit—typically ~900 ms at 50 users. This pattern *could* contend for pool resources at high concurrency.

### Database configuration

From `backend/src/config/__init__.py`:

```python
engine = create_engine(config["DATABASE_URL"], pool_pre_ping=True)
```

No explicit pool parameters. SQLAlchemy defaults apply: `pool_size=5, max_overflow=10`.

---

## Observed failure patterns

### 50-user diagnostic (90 seconds)

```
POST checkout: 53 requests, 3 failures (5.66%)
GET verify orders: 50 requests, 2 failures
GET verify payments: 50 requests, 2 failures
GET verify cart cleared: 50 requests, 1 failure
Connection resets: 1
Exception: "created order was not returned by payments endpoint"
Exception: "created payment was not returned by orders endpoint"
```

### 50-user run 2

```
POST checkout: 50 requests, 22 failures (44%)
Error: "Cart is empty" ×22
```

### Why these errors matter

The "Cart is empty" error comes from:

```python
if cart is None or not cart.items:
    raise HTTPException(status_code=400, detail="Cart is empty")
```

But every virtual user was prepared with exactly one cart containing exactly one item. This inconsistency suggests:

- Stale session state (cart query returns empty when it shouldn't)
- Transaction isolation issues (cart deleted before checkout read it)
- Session/connection acquisition problems (wrong session/connection being used)

**All of these could result from pool exhaustion, but none are definitive proof.**

---

## Recommended validation experiment

### Phase 1: Freeze baseline

Keep existing O1 results unchanged:
- 10 users: ✅ 3/3 runs, 0% failures
- 25 users: ✅ 3/3 runs, 0% failures
- 50 users: ⚠️ Original results (5.66%–44% failures)

This is **O1-baseline-v1**, your control case.

### Phase 2: Run controlled diagnostic variant

**Hypothesis H1:** Increasing SQLAlchemy connection pool capacity will substantially reduce 50-user failures.

**Change only** `backend/src/database/__init__.py` line 11:

```python
engine = create_engine(
    config["DATABASE_URL"],
    pool_pre_ping=True,
    pool_size=50,           # ← ONLY this changes (was 5)
    max_overflow=10,
    pool_timeout=30,        # Add timeout
    pool_recycle=3600,      # Add recycle
)
```

**Keep everything else identical:**
- Same machine, MySQL configuration
- Same Locust setup (50 users, 50/sec spawn rate)
- Same checkout payload, same fixtures
- Same 90-second diagnostic duration
- Same resource monitoring

Then run:

```powershell
& .\backend\.venv\Scripts\python.exe .\load-tests\prepare_test_data.py --users 50

& .\backend\.venv\Scripts\locust.exe `
  -f .\load-tests\locustfile.py `
  --headless `
  --users 50 `
  --spawn-rate 50 `
  --run-time 90s `
  --host http://127.0.0.1:8000 `
  --csv .\experiments\raw-data\O1_50users_poolsize50_diagnostic
```

### Phase 3: Compare results

Build a comparison table:

| Metric | Original (pool=5) | Diagnostic (pool=50) |
|---|---|---|
| Checkout requests | 53 | ? |
| Checkout failures | 3 (5.66%) | ? |
| P50 latency | 980 ms | ? |
| P95 latency | 62 s | ? |
| Max latency | 62.08 s | ? |
| Verification failures | 4 | ? |
| CPU utilization | 8.2–20.7% | ? |
| Memory utilization | 74.4–75.4% | ? |

### Phase 4: Interpret results

**If failures drop to ~0% and latency improves significantly:**
> "At 50 concurrent users, increasing the SQLAlchemy connection pool from 15 (5+10 overflow) to 60 (50+10 overflow) substantially reduced checkout failures and improved P95 latency, indicating that connection pool exhaustion was a primary bottleneck in the baseline configuration."

**If failures remain high:**
> "Connection pool scaling did not resolve 50-user degradation, suggesting the bottleneck lies elsewhere (Uvicorn concurrency, MySQL locks, transaction isolation, or application logic). Further investigation required."

**Either outcome is valid research.**

---

## Why this approach matters for your capstone

1. **Hypothesis vs. Proof:** Distinguishing between them is essential for research credibility.

2. **Real experimental phenomenon:** The 50-user degradation is publishable as an observation, regardless of the root cause.

3. **The diagnosis IS the research:** You're not trying to "fix" the baseline before comparing it to O2. You're investigating what breaks it—that's the research story.

4. **Both outcomes advance knowledge:**
   - If pool fix works → traditional systems need connection pool tuning for 50+ users
   - If pool fix doesn't work → traditional systems have deeper concurrency issues

---

## Summary

| Question | Current Status |
|---|---|
| Why does 50-user test fail? | **Hypothesis: pool exhaustion.** Requires validation. |
| Is pool exhaustion the root cause? | **Unknown.** Validation will determine. |
| What's the baseline status? | O1-baseline-v1 frozen for comparison. |
| Can we run 100 users yet? | No. Understand 50 users first. |
| Is the baseline broken? | Yes, but degradation is the research phenomenon. |

**Key insight:** We have a real experimental phenomenon. Diagnosing its cause is the research itself, not a problem to avoid.
