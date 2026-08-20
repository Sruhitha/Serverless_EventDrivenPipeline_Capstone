# O1 Experiment: Documentation Update (2026-08-20)

## What changed

The bottleneck analysis was reframed from stating a **confirmed root cause** to presenting a **strong hypothesis requiring experimental validation**.

### Why this matters

In rigorous research:

- **Hypothesis:** "Pool exhaustion likely explains the degradation" (testable, falsifiable)
- **Confirmed root cause:** "We proved pool exhaustion is the problem" (requires evidence)

The analysis had shifted too far toward conclusion before validation. This correction ensures scientific rigor.

---

## What the correction means

### Before:
> "Root cause identified: SQLAlchemy connection pool exhaustion"

### After:
> "Strong hypothesis requiring experimental validation. Machine resources are not saturated, ruling out CPU/memory/database limits, but we need proof that pool exhaustion is the actual culprit."

### Key insight

Connection pool **timeout** typically produces `OperationalError`, not 400 "Cart is empty."

So while pool exhaustion is plausible, the specific failure mode requires validation to explain.

---

## Updated documentation

| File | Change |
|---|---|
| `BOTTLENECK_ANALYSIS.md` | Reframed to hypothesis + validation strategy |
| `O1_STATUS_AND_NEXT_STEPS.md` | Clarified phases: freeze baseline → run variant → compare → interpret |

Both files now use consistent terminology:
- ✅ "Confirmed" — validated by experiment
- 🔍 "Hypothesis" — plausible but requires validation
- ❓ "Unknown" — explicitly open questions

---

## The validation experiment

### Phase 1: Freeze baseline
Keep O1-baseline-v1 unchanged (10/25/50 user results from previous runs).

### Phase 2: Run controlled variant
Change **only** `backend/src/database/__init__.py` line 11:
```python
pool_size=50,  # was 5
```

Run the identical 50-user diagnostic.

### Phase 3: Compare
Build side-by-side table of failures, latency, CPU/memory.

### Phase 4: Interpret
**If failures drop:** Pool was the bottleneck ✓  
**If failures persist:** Pool was not the complete explanation ↔ investigate further

Both outcomes are valid research.

---

## Why this is better for your capstone

1. **Scientific rigor:** Hypothesis is testable; conclusion follows from evidence.

2. **Real research story:** "Traditional baseline degrades at 50 users—we diagnosed why" is stronger than "Traditional baseline fails because of this one thing."

3. **Publication-ready:** Either outcome (pool fix works / doesn't work) advances knowledge about FastAPI-MySQL concurrency.

4. **Integrity:** You're not hiding a problem before comparing to O2. You're investigating what the problem IS—that's the research.

---

## Next step

**When you're ready:** Run the pool-size validation diagnostic and report back the comparison table. The framing is now ready to support either outcome.

---

## Files to use

1. [LOCUST_SUMMARY.md](LOCUST_SUMMARY.md) — commands, metrics, results (ready to copy)
2. [BOTTLENECK_ANALYSIS.md](BOTTLENECK_ANALYSIS.md) — hypothesis framework (ready to copy)
3. [O1_STATUS_AND_NEXT_STEPS.md](O1_STATUS_AND_NEXT_STEPS.md) — validation roadmap (ready to follow)

All three documents are now aligned on the hypothesis-validation workflow.
