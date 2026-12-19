# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` as a pure Python function that applies three Finance policy rules to decide whether an expense claim is approved, refused, or needs manager review. The function uses only the data passed as arguments—no AI calls, no file access, no database—making it fast, testable, and impossible to fool with adversarial prompts.

## Functional Requirements

### FR1: FIN-001 Meal limit by grade
The function checks if the claim amount is at or under the meal limit for the employee's grade. The limits come from the `rules` dict: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500.

**Pass:** Amount ≤ limit for the grade (including exactly at the limit)
**Fail:** Amount > limit, or no limit known for the grade (empty string or not in the dict)
**Result on fail:** Decision "manager_review", decided_by ""

The check records: rule_id "FIN-001", a human-readable "checked" message showing the amount compared to the limit (formatted as ₹ with commas), and passed (bool).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: FIN-003 Deadline (30 days)
The function checks if the expense_date is at most `max_age_days` (30) calendar days old, comparing against `today`. Dates are parsed with `date.fromisoformat()` and compared as date objects.

**Pass:** `(today - expense_date).days <= max_age_days` (30 days old passes)
**Fail:** `(today - expense_date).days > max_age_days` (31 days old fails)
**Result on fail:** Decision "refused", decided_by "FIN-003"

The check records: rule_id "FIN-003", a "checked" message showing the expense date, age in days, and the limit, and passed (bool).

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: FIN-008 Duplicate detection
The function refuses a claim if an earlier claim has the same vendor and expense_date. Vendors are compared ignoring case and whitespace differences: normalize with `" ".join(vendor.split()).lower()`.

Build a set of `(normalized_vendor, date_object)` tuples once from `earlier_claims` at the start. Check the new claim's (vendor, date) against this set in O(1) time.

**Pass:** The (vendor, date) pair is not in the set
**Fail:** The pair is in the set
**Result on fail:** Decision "refused", decided_by "FIN-008"

The check records: rule_id "FIN-008", a "checked" message indicating whether a duplicate was found, and passed (bool).

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Run all three checks every time
The function always runs all three checks in order (FIN-001, FIN-003, FIN-008) and returns all three in the `checks` list. This gives the employee and manager full visibility: "over the limit AND past deadline" is more useful than just "over the limit".

**Test:** `test_each_check_says_what_was_compared` (checks all three are present and have the required fields)

### FR5: Decision priority
After running all checks, determine the decision and decided_by:

1. If FIN-008 (duplicate) fails: decision "refused", decided_by "FIN-008"
2. Else if FIN-003 (deadline) fails: decision "refused", decided_by "FIN-003"
3. Else if any check fails (FIN-001 or unknown failure): decision "manager_review", decided_by ""
4. Else all pass: decision "approved", decided_by "AUTO-001"

The duplicate check wins over the deadline check (both are refusals). The meal limit never refuses; it sends to manager review.

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

## Guardrails

**Guardrail G1: Pure function—no I/O, no AI**
The function takes all needed data as arguments: claim details, rules, earlier claims, and today's date. It never calls AI, opens files, queries a database, or reads the system clock. This makes it:
- **Fast:** No network or disk I/O
- **Testable:** Easy to unit test with any date and any claims
- **Tamper-proof:** Cannot be prompt-injected or fooled by adversarial text

**How enforced:** 
- Function signature takes only plain Python data structures
- No imports of AI libraries, file I/O, or datetime.now()
- All tests use hardcoded dates and claim lists

**Test:** All tests in `test_module4.py` run with no API key, no files, no database

**Guardrail G2: Conservative on approval—anything unclear goes to manager**
When the function cannot determine if a claim is clearly fine, it sends it to manager_review, never to approved. Examples:
- Amount over the limit
- No limit known for the employee's grade (empty or missing)
- Any rule check fails that isn't explicitly a refusal

This ensures humans review edge cases, not an algorithm.

**How enforced:**
- Meal limit check: over limit → manager_review
- Unknown grade → manager_review
- Only when all three checks pass → approved

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Meal limit at limit | `test_exactly_at_the_meal_limit_passes` | ₹2,500 for grade 3 passes |
| FR1: One rupee over | `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` | ₹2,501 → manager_review |
| FR1: Limit by grade | `test_the_limit_depends_on_the_grade` | ₹1,800 fails grade 1, passes grade 2 |
| FR1: No limit for grade | `test_no_known_limit_for_the_grade_goes_to_the_manager` | Empty grade → manager_review |
| FR2: 30 days old | `test_thirty_days_old_passes` | Exactly 30 days passes |
| FR2: 31 days old | `test_thirty_one_days_old_is_refused_by_fin_003` | Refused by FIN-003 |
| FR3: Duplicate | `test_a_duplicate_is_refused_by_fin_008` | Same vendor + date → refused FIN-008 |
| FR3: Same vendor, different date | `test_same_vendor_on_another_day_is_not_a_duplicate` | Approved |
| FR5: Priority | `test_a_duplicate_wins_over_the_deadline` | Duplicate over deadline refusal |
| FR4: All checks present | `test_each_check_says_what_was_compared` | 3 checks with checked and passed fields |
| FR5: All pass | `test_a_claim_that_passes_all_three_rules_is_approved` | Decision approved, AUTO-001 |
| Integration | `pytest` all modules | All earlier tests still pass |
| Integration | `ask.py --receipt RC-14.png` then `"Yes, file it"` | Approved AUTO-001 |
| Code quality | `uv run check.py` | All checks PASS |

---

**Implementation note:** Your answer to Q2 was C ("Check both: allow exactly 30 days old as passing"), which is implemented with `(today - expense_date).days <= max_age_days`. This matches the docstring requirement that "30 days passes, 31 fails".
