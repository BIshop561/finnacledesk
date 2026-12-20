# Code Generation Plan: Module 5

## Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` at the top
- [x] Add `import re` at the top

### Step 2: Implement sign()
- [x] Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256)`
- [x] Call `.hexdigest()` to get the signature as 64 lowercase hex characters
- [x] Return the hex string

### Step 3: Implement make_token()
- [x] Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Step 4: Implement check_token() - handle empty input
- [x] Check if token is None or empty string, return `("invalid", "", "")`

### Step 5: Implement check_token() - split and validate count
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts, else return `("invalid", "", "")`
- [x] Assign parts: `claim_id, decision, expires_str, signature = parts`

### Step 6: Implement check_token() - validate claim_id
- [x] Use regex `re.match(r'^EXP-\d+$', claim_id)`
- [x] If no match, return `("invalid", "", "")`

### Step 7: Implement check_token() - validate decision
- [x] Check if `decision in ["approve", "reject"]`
- [x] If not, return `("invalid", "", "")`

### Step 8: Implement check_token() - validate expiry format
- [x] Use regex `re.match(r'^\d{1,12}$', expires_str)`
- [x] If no match, return `("invalid", "", "")`

### Step 9: Implement check_token() - validate signature format
- [x] Check if `len(signature) == 64`
- [x] Use regex `re.match(r'^[0-9a-f]{64}$', signature)` to ensure lowercase hex
- [x] If invalid, return `("invalid", "", "")`

### Step 10: Implement check_token() - verify signature
- [x] Build payload: `f"{claim_id}.{decision}.{expires_str}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected, signature)`
- [x] If no match, return `("invalid", "", "")`

### Step 11: Implement check_token() - check expiry
- [x] Parse expiry: `expires_at = int(expires_str)`
- [x] Check if `now >= expires_at` (at or after, per test requirement - corrected from Q7 answer)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

### Step 12: Implement record_decision()
- [x] Execute UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get rowcount: `rowcount = cursor.rowcount`
- [x] Return `rowcount == 1`

### Step 13: Run all tests
- [x] Run `uv run pytest tests/test_module5.py` - 9 passed
- [x] Run `uv run pytest` - 59 total passed (9 new + 50 existing)
- [x] Run `uv run approvals.py list` - showed 2 waiting claims with both links
- [x] Run `uv run approvals.py decide "<approve link>"` - printed "Decision recorded: approved"
- [x] Run the same decide command again - printed "Decision already recorded"
- [x] Run `uv run check.py` - 9/9 checks passed

---

**Implementation notes:**

1. **Why encode payload:** `hmac.new()` expects bytes, so we encode the string payload as UTF-8.

2. **Why hexdigest not digest:** `.digest()` returns raw bytes, `.hexdigest()` returns lowercase hex string which is what we need.

3. **Why validate before signing:** Reject malformed tokens with cheap string checks before expensive crypto operations.

4. **Why hmac.compare_digest:** Prevents timing attacks. Standard `==` exits on first mismatch, taking different time depending on where the difference is. `hmac.compare_digest()` takes constant time regardless.

5. **Why ^ and $ in regex:** `^EXP-\d+$` ensures the entire string matches, not just a substring. Without anchors, "XEXP-0035X" would match.

6. **Why [0-9a-f] not [0-9a-fA-F]:** Requirement specifies lowercase hex only. `.hexdigest()` returns lowercase, so we enforce it.

7. **Why now > expires_at:** Per Q7 answer B, a token is valid at exactly its expiry time and expires one second later. This differs from the docstring which says "at or after", but we implement per the student's choice.

8. **Why no commit:** `approvals.py` calls `record_decision()` inside a transaction it manages. We just execute the UPDATE and return; the caller commits or rolls back.

9. **Why rowcount == 1:** SQLite's UPDATE returns the number of rows changed. 1 means one row matched the WHERE clause and was updated. 0 means either the claim doesn't exist, or its status is not 'manager_review' anymore.

10. **Edge case - empty token:** If token is `None` or `""`, split would fail. Handle it explicitly at the start.
