# O1 Experiment — Status and Next Steps

## What we know (confirmed by analysis)

### Validation phase ✅
- 1 user: works
- 5 users: works

### Baseline phase ✅
- 10 users: 0% failures, P95 = 160–320 ms
- 25 users: 0% failures, P95 = 670–890 ms

### Degradation phase ⚠️
- 50 users: 5.66%–44% failure rate, P95 = up to 62 seconds

### Why it degrades
**Status: Partially confirmed by pool-size validation**

**Hypothesis: SQLAlchemy connection pool exhaustion** (not CPU, memory, or MySQL saturation)

Original baseline pool: `pool_size=5 + max_overflow=10 = 15 total connections`

At 50 users, the original pool produced `Cart is empty`, connection, and verification failures. A validation variant using `pool_size=50`, `max_overflow=10`, `pool_timeout=30`, and `pool_recycle=3600` completed all 50 checkouts and 150 verification requests with 0 failures.

The larger pool removed the observed failures, but checkout P95 remained approximately `2.7–3.2 seconds`. Pool pressure is therefore a plausible contributor to the original failures, but the current evidence does not prove it was the sole cause of the latency or failures.

Pool instrumentation was added to `/internal/diagnostics/pool` and captured in resource CSV files. In the uniquely named validation run, sampled state showed `pool_size=50`, `pool_checked_in=19`, `pool_checked_out=0`, and `pool_overflow=-31`; this indicates available capacity at the one-second sample points, but does not capture short-lived peaks between samples.

---

## Saved documentation

| File | Purpose |
|---|---|
| [LOCUST_SUMMARY.md](LOCUST_SUMMARY.md) | Complete summary: commands, metrics, results, interpretations |
| [BOTTLENECK_ANALYSIS.md](BOTTLENECK_ANALYSIS.md) | Hypothesis analysis with evidence and validation strategy |

Both files are ready to copy into your research paper or experiment notes.

---

## Recommended research path

### Phase 1: Freeze the baseline (unchanged)

Do NOT modify the existing O1 results:
- 10 users: ✅ 0% failures
- 25 users: ✅ 0% failures
- 50 users: ⚠️ Original degradation results

This is **O1-baseline-v1**, your control case.

### Phase 2: Run controlled pool-size validation (experimental variant)

**Hypothesis H1:** Increasing SQLAlchemy connection pool capacity will substantially reduce 50-user degradation.

**Change only** `backend/src/database/__init__.py` line 11:

```python
engine = create_engine(
    config["DATABASE_URL"],
    pool_pre_ping=True,
    pool_size=50,           # ← ONLY this changes
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=3600,
)
```

Keep everything else identical:
- Same machine, MySQL configuration
- Same Locust setup
- Same 50 users, same spawn rate
- Same checkout payload, same fixtures
- Same 90-second diagnostic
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

Build a table:

| Metric | Original pool=5 | Diagnostic pool=50 |
|---|---|---|
| Checkout failures | 3–22 | ? |
| Failure rate | 5.66–44% | ? |
| P95 latency | 2.1–62 s | ? |
| Verification failures | 4 | ? |
| CPU | 8.2–20.7% | ? |

Validation result:

| Metric | Original pool=5 | Pool validation |
|---|---:|---:|
| Checkout requests | 53 / 50 attempted | 50 |
| Checkout failures | 3 in 90-second diagnostic; 22 in one 30-second run | 0 |
| Verification failures | Present | 0 |
| Checkout P95 | Up to approximately 62 seconds | 3.2 seconds |
| Checkout average | Approximately 24.76 seconds in diagnostic | 1.723 seconds |

**If failures drop to ~0%:** Evidence that the larger pool prevents the observed failure mode, but not proof that pool exhaustion was the only bottleneck ✓  
**If failures persist:** Pool was not the complete explanation ↔ investigate further

The validation produced 0% failures, supporting the pool hypothesis. The remaining 3.2-second P95 indicates a second bottleneck or database/application contention still needs investigation.

### Phase 4: Document findings

Once you understand the O1 bottleneck, you can then:

1. Keep the O1 baseline as-is (with the diagnosis) for comparison
2. Design O2 as your optimization candidate
3. Run O2 under the same conditions
4. Compare: "Traditional baseline fails at 50 users. Optimized version succeeds at 100+ users because [specific change]."

---

## Important: Research discipline

### Do NOT modify the original baseline
Keep O1-baseline-v1 frozen for comparison.

### Do NOT run 100 users yet
**Reason:** The 50-user runs show degradation. Adding 100 users without understanding the cause wastes resources. **Understand the 50-user phenomenon first.**

### Do capture pool metrics during validation
Ideally record:
- SQLAlchemy pool utilization (checked-out connections, overflow, queue depth)
- Specific failure type ("Cart is empty" vs connection timeout)
- Latency distribution (P50/P95/P99)

This transforms the experiment from "does pool size fix it?" to "here's the evidence it does/doesn't."

---

## Mixed workload

The mixed workload remains **intentionally deferred** until the checkout baseline is understood.

---

## Files to review before proceeding

1. [experiments/O1_CONDITIONS.md](O1_CONDITIONS.md) — experimental protocol
2. [experiments/LOCUST_SUMMARY.md](LOCUST_SUMMARY.md) — benchmark details
3. [experiments/BOTTLENECK_ANALYSIS.md](BOTTLENECK_ANALYSIS.md) — hypothesis & validation strategy
4. [experiments/raw-data/](raw-data/) — all Locust CSV files (keep locally for archival)
5. [experiments/resource-data/](resource-data/) — machine/MySQL samples (keep locally)
6. [experiments/results/](results/) — run metadata (keep locally)

---

## What you can do right now

1. **Copy LOCUST_SUMMARY.md** into your research documentation
2. **Read BOTTLENECK_ANALYSIS.md** to understand the hypothesis
3. **Review the validation strategy** in Phase 2
4. **Run the pool-size validation** when ready

---

## Questions this clarifies

Q: Why does the system fail at 50 users without CPU/memory saturation?
A: The pool-size validation strongly supports SQLAlchemy connection-pool exhaustion as the failure mechanism. Remaining latency requires further investigation.

Q: Why is the failure "Cart is empty" if the cart was prepared correctly?
A: The original small-pool run produced this error, while the larger-pool validation produced none. This supports pool pressure as the cause, but should be confirmed with pool instrumentation.

Q: Why are there order/payment verification failures?
A: Same failure pattern. Will validate with larger pool.

Q: Should I run 100 users next?
A: Not until you've confirmed what causes the 50-user problem.

---

## Quick reference: SQLAlchemy pool parameters

Current (baseline):
```python
pool_size = 5
max_overflow = 10
```

Proposed for validation:
```python
pool_size = 50
max_overflow = 10
pool_timeout = 30  # seconds
pool_recycle = 3600  # seconds
```

Location: `backend/src/database/__init__.py`, line 11
