# Requirements Verification Questions: Module 5

## Questions

### Q1: HMAC implementation
How should `sign()` compute the HMAC-SHA256 signature?

**Options:**
A. Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`
B. Use `hashlib.sha256(key + payload.encode("utf-8")).hexdigest()`
C. Use `hmac.digest(key, payload.encode("utf-8"), "sha256").hex()`
D. Other (please describe)

**Recommended:** A — `hmac.new()` with `hashlib.sha256` is the standard HMAC-SHA256 construction. `.hexdigest()` returns lowercase hex. Option B is not HMAC (just sha256), and option C would work but is less explicit about the algorithm.

[Answer]:A

---

### Q2: Token parsing in check_token()
When checking a token's form, in what order should we validate?

**Options:**
A. Split by dots, check count, validate each part, then verify signature
B. Use regex to match the whole pattern at once
C. Verify signature first, then check the form
D. Other (please describe)

**Recommended:** A — Split and validate parts first (cheap checks), then verify the signature (expensive crypto operation) only if the form is valid. This is defense in depth: reject obvious garbage quickly.

[Answer]:A

---

### Q3: Claim ID validation
What constitutes a valid claim ID in the token?

**Options:**
A. Must match pattern `EXP-\d+` exactly (EXP followed by hyphen and one or more digits)
B. Any non-empty string is acceptable
C. Must match `EXP-\d{4}` (exactly 4 digits)
D. Other (please describe)

**Recommended:** A — The docstring says "claim IDs look like EXP-0035", and throughout the codebase they follow this pattern. Use `EXP-\d+` to match any number of digits.

[Answer]:A

---

### Q4: Decision validation
Which decisions are valid in a token?

**Options:**
A. Only "approve" and "reject" (lowercase)
B. "approve", "reject", "approved", "rejected"
C. Any string is acceptable
D. Other (please describe)

**Recommended:** A — The docstring specifies "the decision is approve or reject" (lowercase). These match the keys in `approvals.py`'s `DECISIONS` dict.

[Answer]:A

---

### Q5: Expiry validation
What counts as a valid expiry timestamp in the token?

**Options:**
A. 1 to 12 digits (matches the pattern in approvals.py's TOKEN_PATTERN)
B. Exactly 10 digits (seconds since 1970 until year 2286)
C. Any digits
D. Other (please describe)

**Recommended:** A — The docstring says "the expiry is digits" and `approvals.py` uses the pattern `\d{1,12}`. Allow 1-12 digits for flexibility.

[Answer]:A

---

### Q6: Signature validation
What counts as a valid signature format?

**Options:**
A. Exactly 64 lowercase hexadecimal characters
B. 64 characters from [0-9a-fA-F]
C. Any 64 characters
D. Other (please describe)

**Recommended:** A — The docstring specifies "64 lower-case hexadecimal characters", and `sign()` uses `.hexdigest()` which returns lowercase. Be strict: only accept lowercase hex.

[Answer]:A

---

### Q7: Expiry check
When is a token considered expired?

**Options:**
A. When `now >= expires_at` (at or after the expiry)
B. When `now > expires_at` (strictly after)
C. When `now >= expires_at - 60` (with a 60-second grace period)
D. Other (please describe)

**Recommended:** A — The docstring says "now is at or after the expiry", which means `now >= expires_at`. No grace period: be strict about expiry.

[Answer]:B

---

### Q8: record_decision() return value
What should the function return?

**Options:**
A. True if this click was first (rowcount == 1), False otherwise
B. The new status string if changed, None otherwise
C. A dict with {success: bool, status: str}
D. Other (please describe)

**Recommended:** A — The docstring says "Return True if this click was first" and explains that rowcount 1 means first, 0 means already decided. Return a simple boolean.

[Answer]:A

---

### Q9: record_decision() WHERE clause
What should the WHERE clause check?

**Options:**
A. `WHERE claim_id = ? AND status = 'manager_review'` (exactly these two conditions)
B. `WHERE claim_id = ?` only (check status afterward)
C. `WHERE claim_id = ? AND status = 'manager_review' AND decided_by = ''` (check decided_by too)
D. Other (please describe)

**Recommended:** A — The docstring specifies "WHERE the claim_id matches AND status is still 'manager_review'". Two conditions, exactly as stated. The decided_by field is not part of the guard.

[Answer]:A

---

## Assumptions

1. **Token encoding:** All token parts are ASCII (claim ID, decision, expiry, signature), so we can safely split on dots and validate without encoding issues.

2. **Key is bytes:** The key parameter is already bytes (32 random bytes), not a string. No encoding needed.

3. **Payload construction:** The payload for the signature is the first three parts joined with dots: `"{claim_id}.{decision}.{expires_at}"`.

4. **Empty inputs:** If `check_token()` receives an empty string or None, it should return `("invalid", "", "")` without crashing.

5. **Database state:** `record_decision()` assumes the claim exists in the database. If it doesn't exist, the UPDATE will affect 0 rows, returning False (not an error).

6. **Connection is open:** The `conn` parameter to `record_decision()` is an open, valid connection. No need to check.

7. **Transaction management:** `record_decision()` runs inside a transaction that `approvals.py` manages. We call `cursor.execute()` but never commit or rollback.

8. **Thread safety:** The guarded UPDATE with `status = 'manager_review'` in the WHERE clause handles concurrent clicks. SQLite's IMMEDIATE transaction mode (set by `approvals.py`) prevents race conditions.

9. **Case sensitivity:** Decision values "approve" and "reject" are case-sensitive. "Approve" or "REJECT" are invalid.

---

Please fill in your answers in the `[Answer]:` lines above.
