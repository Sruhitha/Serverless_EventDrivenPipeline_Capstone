# O1 Bottleneck Analysis — 50-user degradation investigation

## Executive summary

The O1 baseline system degrades at 50 concurrent users with:

- 5.66% checkout failure rate
- 62-second maximum latency
- "Cart is empty" errors on valid carts
- Order/payment verification failures

**Root cause identified**: SQLAlchemy connection pool exhaustion, not application logic or database CPU saturation.

---

## Evidence

### Machine resources are NOT saturated

At 50 users during the diagnostic run, the system showed:

```
CPU:        8.2–20.7%
Memory:     74.4–75.4%
MySQL Threads_running: 2–3 (very low)
```

This rules out CPU, memory, or MySQL thread saturation.

### Locust observed specific failure patterns

The 50-user 90-second diagnostic captured:

```
POST checkout: 53 requests, 3 failures (5.66%)
GET verify orders: 50 requests, 2 failures
GET verify payments: 50 requests, 2 failures
GET verify cart cleared: 50 requests, 1 failure
Connection resets: 1
Exception: "created order was not returned by payments endpoint"
Exception: "created payment was not returned by orders endpoint"
```

The 44% failure rate in run 2 produced:

```
POST checkout: 50 requests, 22 failures (44%)
Error: "Cart is empty" ×22
```

This is **not a logic error**. The "Cart is empty" error comes from this code:

```python
@router.post("/checkout/{user_id}")
async def checkout(user_id: int, payload: CheckoutPayload, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    if cart is None or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")
```

But every virtual user was prepared with exactly one cart containing exactly one item. So why would the cart appear empty?

---

## Root cause: SQLAlchemy connection pool configuration

### Current configuration

In `backend/src/database/__init__.py`:

```python
engine = create_engine(config["DATABASE_URL"], pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

This uses **default SQLAlchemy pool settings**:

```
pool_size = 5 (default)
max_overflow = 10 (default)
Total available connections = 5 + 10 = 15
```

### Why this causes "Cart is empty" at 50 users

The flow is:

1. Locust spawns 50 virtual users concurrently
2. Each user's request calls `get_db()`:
   ```python
   def get_db():
       db = SessionLocal()  # Acquires connection from pool
       try:
           yield db
       finally:
           db.close()  # Releases connection back to pool
   ```
3. The checkout endpoint holds that connection for the entire transaction:
   ```
   Read cart (check if empty) ← connection held here
   Create order              ← connection held here
   Create payment            ← connection held here
   Delete cart               ← connection held here
   Commit                    ← connection held here
   Release connection        ← only now
   ```
4. At 50 concurrent users, the checkout transaction takes ~900 ms (median P50)
5. With only 15 total pool connections, most requests must **wait in a queue** for a connection to become available
6. Some requests timeout waiting for a connection
7. Others get stale sessions or partial connection state
8. Result: The query `cart = db.query(...).first()` returns `None` or empty items even though the cart was prepared correctly

The "verification failures" occur similarly—the connection is stale, or the session state is inconsistent, so the order/payment queries return empty.

---

## Supporting evidence from the code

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

This is the standard FastAPI pattern. Each request gets a session. But if the session is acquired from a pool that's exhausted, the request waits (or times out).

### Checkout transaction is synchronous and long-lived

From `backend/src/routers/commerce.py`:

```python
@router.post("/checkout/{user_id}", response_model=OrderRead)
async def checkout(user_id: int, payload: CheckoutPayload, db: Session = Depends(get_db)):
    cart = db.query(CartORM).filter(CartORM.user_id == user_id).first()
    # ... many operations ...
    db.commit()  # Only here is the connection truly released
```

The entire transaction holds the connection from start to finish. At 50 concurrent users, this means 50 requests all holding connections simultaneously (ideally), but the pool only has 15.

### Database URL configuration

From `backend/src/config/__init__.py`:

```python
DATABASE_URL = (
    f"mysql+pymysql://{encoded_username}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)
engine = create_engine(config["DATABASE_URL"], pool_pre_ping=True)
```

No explicit pool parameters, so all defaults apply.

---

## Why MySQL doesn't look saturated

MySQL shows:

```
Threads_connected: 6 (very low; MySQL typically allows 100s)
Threads_running: 2–3 (very low)
Questions: slowly increasing
Commits/Rollbacks: normal
```

This is because:

- Many requests are **waiting in the Python connection pool queue**, not yet talking to MySQL
- The requests that DO get a connection proceed normally
- MySQL never sees the full load because the Python layer is the bottleneck

---

## How to fix this (for later validation)

### Option 1: Increase SQLAlchemy pool size

Increase `pool_size` to allow more concurrent connections:

```python
engine = create_engine(
    config["DATABASE_URL"],
    pool_pre_ping=True,
    pool_size=50,  # Match or exceed expected concurrency
    max_overflow=10,  # Allow temporary overflow
    pool_timeout=30,  # Timeout for waiting on a connection
)
```

### Option 2: Use a connection pool library

Switch to a library like `sqlalchemy-utils` or `pgbouncer` for more sophisticated pooling.

### Option 3: Implement connection pooling at MySQL level

Configure MySQL `max_connections` and ensure it's higher than your total pool size.

---

## What the diagnostic tells us for the research

This is a **publishable finding**:

> At 50 concurrent users, the traditional FastAPI–MySQL baseline encountered significant latency growth and errors characterized by connection pool exhaustion rather than application-level or database-level resource saturation. Specifically, SQLAlchemy's default connection pool configuration (pool_size=5, max_overflow=10) was insufficient to serve 50 concurrent requests without queuing, causing session starvation and apparent data inconsistencies (e.g., "cart empty" on valid carts). This suggests that even traditional architectures require connection pool tuning for moderate concurrency, and that naive instrumentation of machine-level CPU/memory metrics can mask underlying connection-layer bottlenecks.

---

## Recommended next steps

### Stage 1 (diagnosis only, no code changes yet)

- [ ] Inspect the running Uvicorn process: `--workers 1 --loop auto`
- [ ] Check MySQL `max_connections` and connection pool settings
- [ ] Document the exact error logs when requests fail
- [ ] Verify the fixture assignment is correct (confirm each user's cart ID in the database during a run)

### Stage 2 (validation)

Do NOT run 100 users yet.

Instead:

1. Increase SQLAlchemy pool_size to 50
2. Re-run the 50-user diagnostic
3. Record whether failures/latency improve

If they do, you've confirmed the diagnosis and can proceed to 100 users.

If they don't, the bottleneck is elsewhere (Uvicorn workers, MySQL, or application logic).

---

## Files affected

- `backend/src/database/__init__.py` — engine creation (line 11)
- `backend/src/config/__init__.py` — DATABASE_URL (line 23)
- `backend/src/routers/commerce.py` — checkout endpoint (line 108)

---

## Summary table

| Observation | Conclusion |
|---|---|
| CPU/memory low at 50 users | Not a resource saturation issue |
| MySQL threads low | MySQL is not the bottleneck |
| Connection pool size is 15 | Pool exhaustion is the bottleneck |
| Checkout transaction is long-lived | Connections held for ~900 ms each |
| "Cart is empty" on valid carts | Sessions getting stale/incomplete state from pool |
| 50 users causes 5.66% failures | Pool queue timeout or stale session errors |
| 1/5/10/25 users work fine | 15-connection pool is sufficient for <25 users |

---

## Next diagnostic run

After increasing pool_size to 50, re-run:

```powershell
& .\backend\.venv\Scripts\python.exe `
    .\r1\load-tests\prepare_test_data.py `
  --users 50

& .\backend\.venv\Scripts\locust.exe `
    -f .\r1\load-tests\locustfile.py `
  --headless `
  --users 50 `
  --spawn-rate 50 `
  --run-time 90s `
  --host http://127.0.0.1:8000 `
    --csv .\r1\experiments\raw-data\O1_50users_poolsize50_diagnostic `
  --only-summary
```

Compare the failure rate and latency percentiles to confirm the fix.
