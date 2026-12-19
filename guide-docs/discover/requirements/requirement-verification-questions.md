# Requirements Verification Questions: Module 4

## Questions

### Q1: Date parsing
The claim's `expense_date` arrives as a string "YYYY-MM-DD". How should decide_claim parse it to compare with `today`?

**Options:**
A. Use `datetime.strptime(expense_date, "%Y-%m-%d").date()`
B. Use `date.fromisoformat(expense_date)` (simpler, Python 3.7+)
C. Split the string and construct date manually: `date(*map(int, expense_date.split("-")))`
D. Other (please describe)

**Recommended:** B — `date.fromisoformat()` is the standard way to parse ISO 8601 dates, it's concise, and it's what the codebase uses elsewhere.

[Answer]:B

---

### Q2: Age calculation
To check if a claim is at most 30 days old, should we:

**Options:**
A. Calculate `(today - expense_date).days <= max_age_days`
B. Calculate `(today - expense_date).days < max_age_days`
C. Check both: allow exactly 30 days old as passing
D. Other (please describe)

**Recommended:** A — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)", meaning 30 days is included. Use `<=` to include the boundary.

[Answer]:C

---

### Q3: Vendor normalization
To compare vendors ignoring capitals and extra spaces, what's the most efficient approach?

**Options:**
A. `vendor.strip().lower()` (removes leading/trailing spaces, converts to lowercase)
B. `" ".join(vendor.split()).lower()` (collapses all whitespace, converts to lowercase)
C. `re.sub(r"\s+", " ", vendor.strip()).lower()` (regex to normalize spaces)
D. Other (please describe)

**Recommended:** B — `" ".join(vendor.split())` is the standard Python idiom for collapsing multiple spaces to single spaces, and it handles tabs and other whitespace too. It's clear and efficient.

[Answer]:B

---

### Q4: Duplicate set structure
For the duplicate check, should the set store:

**Options:**
A. Tuples of `(normalized_vendor, expense_date_string)` from earlier_claims
B. Tuples of `(normalized_vendor, date_object)` where date is parsed from expense_date
C. Just vendor strings, check dates separately
D. Other (please describe)

**Recommended:** B — Store parsed date objects in the set so the new claim's date (also parsed) can be directly compared. This keeps the comparison consistent (date to date, not date to string).

[Answer]:B

---

### Q5: Check order and early exit
If a claim fails the meal limit (FIN-001), should we:

**Options:**
A. Still run all three checks and return all results, decision "manager_review"
B. Stop after the first failure and return only that check
C. Run all checks but only return the first failure
D. Other (please describe)

**Recommended:** A — Return all three checks every time so the employee and manager see the full picture: "over the limit AND past deadline" is more informative than just "over the limit". The decision is determined by the most severe failure.

[Answer]:A

---

### Q6: Order of refusal reasons
If a claim fails multiple rules, the docstring says duplicates win over deadline. What about meal limit failures?

**Options:**
A. Duplicates (FIN-008) > Deadline (FIN-003) > Meal limit (manager review, not refusal)
B. Check duplicates first, refuse if found; then deadline, refuse if late; then meal limit, manager review if over
C. All three checks run, but decision priority is: duplicate refuse > deadline refuse > meal over > all pass
D. Other (please describe)

**Recommended:** B — The docstring says check in order (FIN-001, FIN-003, FIN-008) but *decide* by severity: duplicate wins over deadline (both are refusals), and meal limit over doesn't refuse but goes to manager. Run checks in document order, decide by: FIN-008 refuse > FIN-003 refuse > any other failure = manager_review > all pass = approved.

[Answer]:B

---

## Assumptions

1. **Date string format:** The `expense_date` in the claim dict is always a valid "YYYY-MM-DD" string. If it's malformed, `date.fromisoformat()` will raise an exception, which is correct behavior (don't approve a broken claim).

2. **Earlier claims structure:** Each dict in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in "YYYY-MM-DD" format). Missing fields would cause errors, which is acceptable for this pure function (the caller ensures data quality).

3. **Grade matching:** The grade in the claim dict is a string like "1", "2", "3", or "" (empty if unknown). It's compared as a string against the keys in `rules["meal_limit"]` dict.

4. **Empty grade:** If the claim's grade is "" or not found in the meal_limit dict, there's no known limit, so the claim goes to manager_review (never to approval).

5. **Amount type:** The claim's `amount` is already a number (int or float), not a string. No parsing needed.

6. **Rules dict structure:** The `rules` dict always has the two keys: `meal_limit` (dict of grade -> amount) and `max_age_days` (int).

7. **Check message format:** The "checked" field should be human-readable, explaining what was compared and the values. For example: "₹2,600 against the grade 3 limit of ₹2,500" or "expense date 2026-11-08 is 31 days old (limit: 30 days)".

8. **Decimal formatting:** Use ₹ symbol and format numbers with comma separators for readability in check messages.

---

Please fill in your answers in the `[Answer]:` lines above.
