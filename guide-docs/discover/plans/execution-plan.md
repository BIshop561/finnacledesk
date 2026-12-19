# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**Changes:**
- Import `date` from `datetime` (already imported in the file)
- Implement `decide_claim(claim, rules, earlier_claims, today)` that:
  - Parses the claim's expense_date to a date object
  - Builds a set of (normalized_vendor, date) tuples from earlier_claims for O(1) duplicate lookup
  - Runs three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
  - Each check produces a check dict with rule_id, name, checked (human-readable), passed (bool)
  - Determines decision and decided_by based on which checks failed
  - Returns dict with decision, decided_by, and checks list

**Location:** Replace the `raise NotImplementedError` in the existing function

## Tests to Run

### Unit tests
1. `uv run pytest tests/test_module4.py` - all 11 tests must pass

### Integration tests
2. `uv run pytest` - all tests including earlier modules must pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` - read receipt
4. `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"

### Code quality
5. `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- **Will not** change `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other files
- **Will not** modify the locked test file `tests/test_module4.py`
- **Will not** add AI calls, file I/O, or database access inside `decide_claim()`
- **Will not** add new rules beyond FIN-001, FIN-003, FIN-008
- **Will not** change the rules dict structure or add configuration
- **Will not** add logging or error handling beyond letting exceptions propagate
- **Will not** add caching or optimization beyond the duplicate set
- **Will not** format currency in decide_claim (that's claim_decision.py's job)
- **Will not** add email notifications or external integrations
- **Will not** modify the AUTO-001 guardrails (those are in claim_decision.py)

## Work Units

This is **one unit of work:**
- Implement the `decide_claim()` function with:
  - Date parsing and age calculation
  - Vendor normalization and duplicate set construction
  - Three check functions or inline logic
  - Decision priority logic
  - Return dict construction
- Verify it passes all tests

The work is small enough to complete in one code generation cycle (the function is about 60-80 lines).

## Decision Logic Flow

For clarity, here's the decision tree:

```
1. Run all three checks:
   - FIN-001: amount <= meal_limit[grade] (if grade in limits)
   - FIN-003: (today - expense_date).days <= max_age_days
   - FIN-008: (normalized_vendor, expense_date) not in earlier_claims_set

2. Determine decision:
   IF FIN-008 failed:
       decision = "refused", decided_by = "FIN-008"
   ELSE IF FIN-003 failed:
       decision = "refused", decided_by = "FIN-003"
   ELSE IF any check failed (FIN-001 or no checks passed):
       decision = "manager_review", decided_by = ""
   ELSE (all passed):
       decision = "approved", decided_by = "AUTO-001"

3. Return {decision, decided_by, checks}
```
