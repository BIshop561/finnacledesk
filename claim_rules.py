"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the claim's expense_date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    earlier_set = set()
    for earlier in earlier_claims:
        normalized_vendor = " ".join(earlier["vendor"].split()).lower()
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((normalized_vendor, earlier_date))
    
    # Step 3: Initialize the checks list
    checks = []
    
    # Step 4: Check FIN-001 Meal limit
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        meal_limit_passed = claim["amount"] <= limit
        checked_msg = f"₹{claim['amount']:,.0f} against the grade {grade} limit of ₹{limit:,.0f}"
    else:
        meal_limit_passed = False
        checked_msg = f"no meal limit known for grade '{grade}'"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": f"Meal limit for grade {grade}" if limit else "Meal limit",
        "checked": checked_msg,
        "passed": meal_limit_passed
    })
    
    # Step 5: Check FIN-003 Deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    deadline_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": f"Within {max_age} days",
        "checked": f"expense date {expense_date} is {age_days} days old (limit: {max_age} days)",
        "passed": deadline_passed
    })
    
    # Step 6: Check FIN-008 Duplicate
    normalized_vendor = " ".join(claim["vendor"].split()).lower()
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    duplicate_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": "duplicate found" if is_duplicate else "no duplicate found",
        "passed": duplicate_passed
    })
    
    # Step 7: Determine decision and decided_by
    if not duplicate_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not meal_limit_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        # All checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

