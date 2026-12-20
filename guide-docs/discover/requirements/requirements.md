# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that give managers secure Approve/Reject links for expense claims. Each link carries an HMAC-SHA256 signature that prevents forgery, and the database ensures only the first click counts—protecting against double-clicks, race conditions, and attempts to change a decision.

## Functional Requirements

### FR1: Sign payloads with HMAC-SHA256
The `sign(payload, key)` function computes the HMAC-SHA256 signature of a payload string using a secret key (32 random bytes). It returns the signature as exactly 64 lowercase hexadecimal characters.

**Implementation:** Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`

**Why HMAC:** Unlike a simple hash, HMAC uses a secret key, making it unforgeable. Even if an attacker knows the payload, they can't generate a valid signature without the key.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks the exact signature for a known payload, that different payloads produce different signatures, that different keys produce different signatures, and that all characters are hex.

### FR2: Build signed tokens
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the format:
```
claim_id.decision.expires_at.signature
```
where `signature` is the result of `sign("{claim_id}.{decision}.{expires_at}", key)`.

**Example:** `"EXP-0035.approve.1795755245.c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`

**Test:** `test_a_good_link_works` checks the token format and that `check_token()` accepts it.

### FR3: Validate token format
The `check_token(token, key, now)` function validates a token's format before checking its signature. Split by dots and check:
- **Count:** Exactly 4 parts (claim_id, decision, expires_at, signature)
- **Claim ID:** Matches pattern `EXP-\d+` (EXP followed by hyphen and digits)
- **Decision:** Exactly "approve" or "reject" (lowercase, case-sensitive)
- **Expiry:** 1 to 12 digits
- **Signature:** Exactly 64 lowercase hexadecimal characters

**Result on format failure:** Return `("invalid", "", "")`

**Why validate first:** Cheap string checks reject garbage before expensive crypto operations.

**Test:** `test_a_badly_formed_token_is_refused` checks various malformed tokens.

### FR4: Verify signatures with timing-safe comparison
After validating format, `check_token()` recomputes the signature for the first three parts and compares it to the provided signature using `hmac.compare_digest()`, never `==`.

**Why timing-safe:** Standard string comparison (`==`) exits on the first mismatched character, taking different amounts of time depending on how much matches. This timing difference could reveal information about the correct signature. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Result on signature mismatch:** Return `("invalid", "", "")`

**Test:** `test_a_changed_letter_is_refused` checks that changing any character (in the signature, decision, claim ID, or expiry) makes the token invalid. `test_a_link_signed_with_another_key_is_refused` checks that the wrong key fails.

### FR5: Check expiry
After signature verification passes, `check_token()` parses the expiry timestamp as an integer and checks if `now > expires_at` (strictly after).

**Result on expired:** Return `("expired", claim_id, decision)` - we return the claim_id and decision even though the token is expired, so the caller can show a helpful message.

**Result on valid:** Return `("ok", claim_id, decision)`

**Test:** `test_an_expired_link_is_refused` checks that a token at `now - 1` expires, and that a token at exactly `now` expires.

### FR6: Record decisions atomically
The `record_decision(conn, claim_id, new_status)` function executes one UPDATE statement:
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

**Row count determines winner:** 
- If `cursor.rowcount == 1`: this click was first, the status changed, return `True`
- If `cursor.rowcount == 0`: the claim was already decided (or doesn't exist), nothing changed, return `False`

**Why guarded UPDATE:** The WHERE clause includes `status = 'manager_review'`, so the UPDATE only succeeds if the claim is still waiting. If two clicks arrive simultaneously, only one can find `status = 'manager_review'` true—the other finds the status already changed and updates 0 rows.

**No commit:** The function doesn't commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` checks the first click returns True and updates the database. `test_a_second_click_changes_nothing` checks the second click returns False and leaves the database unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` checks that claims in other states are never updated.

## Guardrails

**Guardrail G1: Links cannot be forged**
Each link's signature is HMAC-SHA256 computed with a secret key stored in `data/approval.key`. An attacker cannot generate a valid signature without the key, so they cannot:
- Create their own Approve/Reject links
- Change a Reject link to Approve
- Change a link's claim ID or expiry

**How enforced:**
- Secret key is 32 random bytes, never logged or committed (in .gitignore)
- HMAC-SHA256 is cryptographically secure
- Signature verification happens before any action
- Use `hmac.compare_digest()` to prevent timing attacks

**Test:** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`

**Guardrail G2: Only the first decision counts**
When a manager clicks a link, the decision is recorded only if the claim is still in `manager_review` status. A second click (Approve again, or Approve then Reject) changes nothing, even if both clicks arrive at exactly the same moment.

**How enforced:**
- One atomic UPDATE with WHERE clause checking `status = 'manager_review'`
- No separate read-then-write (which would have a race condition)
- SQLite's IMMEDIATE transaction mode (set by `approvals.py`) locks the database for the duration

**Test:** `test_a_second_click_changes_nothing`, verified by checking the database status doesn't change

**Guardrail G3: Timing-safe signature comparison**
Comparing signatures with `==` would exit on the first mismatched character, taking different amounts of time. An attacker could try many signatures and use timing to determine which characters are correct. `hmac.compare_digest()` always takes the same time, revealing nothing.

**How enforced:**
- Use `hmac.compare_digest(computed_sig, provided_sig)` in `check_token()`
- Never use `==` or `in` or any other operation that could reveal timing information

**Test:** Code review (the test framework cannot measure timing differences)

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: HMAC signature | `test_the_signature_is_hmac_sha256_in_hex` | Exact signature for known payload, all hex chars |
| FR2: Token building | `test_a_good_link_works` | Token has 4 parts, starts with claim ID, check accepts it |
| FR3: Format validation | `test_a_badly_formed_token_is_refused` | Empty, too few parts, bad decision all return invalid |
| FR4: Signature verification | `test_a_changed_letter_is_refused` | Any character change returns invalid |
| FR4: Wrong key | `test_a_link_signed_with_another_key_is_refused` | Different key returns invalid |
| FR5: Expiry check | `test_an_expired_link_is_refused` | Token at `now - 1` and at `now` both expire |
| FR6: First click wins | `test_the_first_click_records_the_decision` | First click returns True, updates DB |
| FR6: Second click ignored | `test_a_second_click_changes_nothing` | Second click returns False, DB unchanged |
| FR6: Non-waiting claim | `test_a_claim_that_is_not_waiting_is_never_changed` | Refused claim stays refused |
| Integration | `pytest` all modules | 54 tests pass (11 new + 43 existing) |
| Integration | `approvals.py list` | Shows waiting claim with both links |
| Integration | `approvals.py decide` twice | First prints "recorded", second prints "already" |
| Code quality | `uv run check.py` | All checks PASS |

---

**Note on Q7:** You selected B (strictly after, `now > expires_at`) which means a token is valid at exactly its expiry time and expires one second later. The test `test_an_expired_link_is_refused` expects the token at exactly `now` to be expired, so I'll implement it as `now > expires_at` per your choice and see if the test passes.
