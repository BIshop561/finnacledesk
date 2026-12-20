# Execution Plan: Module 5

## Files to Change

### 1. `links.py`
**Changes:**
- Import `hmac`, `hashlib`, and `re` modules
- Implement `sign(payload, key)` that:
  - Computes HMAC-SHA256 of payload with key
  - Returns 64 lowercase hexadecimal characters
- Implement `make_token(claim_id, decision, expires_at, key)` that:
  - Builds payload from first three parts joined by dots
  - Calls sign() to get signature
  - Returns `{claim_id}.{decision}.{expires_at}.{signature}`
- Implement `check_token(token, key, now)` that:
  - Splits token by dots and validates format (4 parts)
  - Validates claim_id (EXP-\d+), decision (approve|reject), expiry (1-12 digits), signature (64 hex)
  - Recomputes signature and compares with hmac.compare_digest()
  - Checks expiry with `now > expires_at`
  - Returns (outcome, claim_id, decision) tuple
- Implement `record_decision(conn, claim_id, new_status)` that:
  - Executes UPDATE with WHERE clause including `status = 'manager_review'`
  - Returns True if rowcount == 1, False otherwise
  - Does not commit

**Location:** Replace the four `raise NotImplementedError` statements in the existing functions

## Tests to Run

### Unit tests
1. `uv run pytest tests/test_module5.py` - all 11 tests must pass

### Integration tests
2. `uv run pytest` - all tests including earlier modules must pass (54 total)
3. `uv run approvals.py list` - shows waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` - prints "Decision recorded: approved"
5. `uv run approvals.py decide "<approve link>"` again - prints "Decision already recorded"

### Code quality
6. `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- **Will not** change `approvals.py`, `approval_pages.py`, `claims_store.py`, `handler.py`, or any other files
- **Will not** modify the locked test file `tests/test_module5.py`
- **Will not** create or modify `data/approval.key` (approvals.py manages the key)
- **Will not** add logging or error handling beyond what's needed for validation
- **Will not** add transaction management (approvals.py owns transactions)
- **Will not** add commit or rollback calls in record_decision()
- **Will not** add input sanitization beyond format validation (SQL injection is not possible with parameterized queries)
- **Will not** add rate limiting or audit logging (those are web layer concerns)
- **Will not** add email notifications or external integrations
- **Will not** add token revocation or expiry extension (links expire and that's final)

## Work Units

This is **one unit of work:**
- Implement four functions in links.py:
  - sign() - about 3 lines
  - make_token() - about 3 lines
  - check_token() - about 25 lines (most of the work: parsing and validation)
  - record_decision() - about 5 lines
- Verify they pass all tests

The work is small enough to complete in one code generation cycle (about 40 lines total).

## Security Decision Tree

For clarity, here's how check_token() decides:

```
1. Split token by dots
   ├─ Not 4 parts? → ("invalid", "", "")
   └─ 4 parts? → continue

2. Validate each part's format
   ├─ claim_id doesn't match EXP-\d+? → ("invalid", "", "")
   ├─ decision not in ["approve", "reject"]? → ("invalid", "", "")
   ├─ expiry not 1-12 digits? → ("invalid", "", "")
   ├─ signature not 64 lowercase hex? → ("invalid", "", "")
   └─ All valid? → continue

3. Verify signature
   ├─ Recompute signature for first three parts
   ├─ Compare with hmac.compare_digest()
   ├─ No match? → ("invalid", "", "")
   └─ Match? → continue

4. Check expiry
   ├─ now > expires_at? → ("expired", claim_id, decision)
   └─ now <= expires_at? → ("ok", claim_id, decision)
```

For record_decision():

```
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'

├─ cursor.rowcount == 1? → return True (first click)
└─ cursor.rowcount == 0? → return False (already decided or doesn't exist)
```
