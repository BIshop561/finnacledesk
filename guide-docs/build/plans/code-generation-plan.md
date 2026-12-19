# Code Generation Plan: Module 4

## Steps

### Step 1: Parse the claim's expense_date
- [x] Use `date.fromisoformat(claim["expense_date"])` to parse the YYYY-MM-DD string to a date object
- [x] Store in a local variable `expense_date` for use in checks

### Step 2: Build the duplicate detection set
- [x] Create an empty set `earlier_set`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim:
  - [x] Normalize the vendor: `" ".join(earlier["vendor"].split()).lower()`
  - [x] Parse the date: `date.fromisoformat(earlier["expense_date"])`
  - [x] Add tuple `(normalized_vendor, date_obj)` to the set
- [x] This set enables O(1) duplicate lookup

### Step 3: Initialize the checks list
- [x] Create empty list `checks = []`

### Step 4: Check FIN-001 Meal limit
- [x] Get the grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If limit is found:
  - [x] Check if `claim["amount"] <= limit`
  - [x] Build check dict with rule_id "FIN-001", name "Meal limit for grade {grade}", checked message showing amount vs limit, passed bool
- [x] If no limit found (grade not in dict):
  - [x] Check fails (passed = False)
  - [x] Build check dict indicating no limit known for the grade
- [x] Append check to `checks` list
- [x] Store the passed result in a variable `meal_limit_passed`

### Step 5: Check FIN-003 Deadline
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Get max_age from `rules["max_age_days"]`
- [x] Check if `age_days <= max_age`
- [x] Build check dict with rule_id "FIN-003", name "Within {max_age} days", checked message showing expense date and age, passed bool
- [x] Append check to `checks` list
- [x] Store the passed result in a variable `deadline_passed`

### Step 6: Check FIN-008 Duplicate
- [x] Normalize the claim's vendor: `" ".join(claim["vendor"].split()).lower()`
- [x] Create lookup tuple: `(normalized_vendor, expense_date)`
- [x] Check if tuple is NOT in `earlier_set`
- [x] Build check dict with rule_id "FIN-008", name "Not a duplicate", checked message indicating if duplicate found, passed bool
- [x] Append check to `checks` list
- [x] Store the passed result in a variable `duplicate_passed`

### Step 7: Determine decision and decided_by
- [x] Apply decision priority logic:
  - [x] If `not duplicate_passed`: decision = "refused", decided_by = "FIN-008"
  - [x] Else if `not deadline_passed`: decision = "refused", decided_by = "FIN-003"
  - [x] Else if `not meal_limit_passed` or not all checks passed: decision = "manager_review", decided_by = ""
  - [x] Else: decision = "approved", decided_by = "AUTO-001"

### Step 8: Return the result
- [x] Return dict with keys: `decision`, `decided_by`, `checks`
- [x] The checks list should have exactly 3 items in order: FIN-001, FIN-003, FIN-008

### Step 9: Format the "checked" messages
- [x] FIN-001: Use ₹ symbol and format with commas: `f"₹{amount:,.0f} against the grade {grade} limit of ₹{limit:,.0f}"`
- [x] FIN-003: Show date and age: `f"expense date {expense_date} is {age_days} days old (limit: {max_age} days)"`
- [x] FIN-008: Simple message: `"duplicate found"` or `"no duplicate found"`

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module4.py` - expect 11 passed
- [x] Run `uv run pytest` - expect all tests including earlier modules pass
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` - expect receipt reading
- [x] Run `uv run ask.py "Yes, file it" --as E012` - expect "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` - expect all PASS

---

**Implementation notes:**

1. **Why normalize vendors this way:** `" ".join(vendor.split()).lower()` handles multiple spaces, tabs, leading/trailing whitespace, and case all at once. "Cafe  Aroma " becomes "cafe aroma", which matches "CAFE AROMA".

2. **Why date objects in the set:** Storing parsed dates (not strings) in `earlier_set` means we can compare directly without parsing the new claim's date twice.

3. **Why check all three rules:** Even if FIN-001 fails, we still run FIN-003 and FIN-008 to give the manager full context. The decision uses priority (duplicate > deadline > other), but the checks list shows all results.

4. **Why this order matters:** The docstring specifies running checks in order FIN-001, FIN-003, FIN-008, even though the decision priority is FIN-008 > FIN-003 > FIN-001. This matches how the rules are written in the handbook.

5. **Edge case - empty grade:** If `grade` is `""` (empty string), `rules["meal_limit"].get(grade)` returns `None`, so the check fails and goes to manager_review. This is correct: we can't approve without knowing the limit.

6. **Edge case - exactly at limit:** The test `test_exactly_at_the_meal_limit_passes` checks that `amount = 2500` for grade 3 (limit 2500) passes. Use `<=` not `<`.

7. **Edge case - exactly 30 days old:** The test `test_thirty_days_old_passes` checks that 30 days old passes. Use `<=` not `<`.
