# Code Generation Plan: Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

### Step 2: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` as a Pydantic `BaseModel` class with no fields
- [x] Place it after the `SearchHandbookInput` model, before the tool functions

### Step 3: Create the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring describing:
  - What the tool returns (JSON list of the employee's expense claims)
  - That it takes no input (the employee identity comes from the system)
  - All 9 fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as integer), status, decided_by, submitted_on (YYYY-MM-DD)
  - Sort order: newest first by submitted_on

### Step 4: Check for asker_id in metadata
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Raise `ValueError` with message "No asker_id in request metadata" if `asker_id is None`

### Step 5: Read and parse the CSV file
- [x] Resolve path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file with UTF-8 encoding
- [x] Use `csv.DictReader` to read claims
- [x] Convert reader to list to allow multiple passes

### Step 6: Filter claims for the requesting employee
- [x] Filter the claims list where `claim["employee_id"] == asker_id`
- [x] Store filtered claims in a list

### Step 7: Sort claims newest first
- [x] Sort filtered claims by `submitted_on` field in descending order using `sorted()` with `reverse=True`

### Step 8: Format dates and amounts
- [x] For each claim, ensure `expense_date` and `submitted_on` are formatted as YYYY-MM-DD strings (they already are from CSV)
- [x] Convert `amount` field from string to integer: `int(claim["amount"])`
- [x] Build result list with formatted claims

### Step 9: Log the call
- [x] Use `logger.info()` to log: "get_my_expense_claims called by {asker_id}, returned {count} claim(s)"

### Step 10: Return JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` to serialize the claims list
- [x] Return the JSON string

### Step 11: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` - expect 7 passed
- [x] Run `uv run tools_check.py --as E017` - expect 1 claim (EXP-0033)
- [x] Run `uv run tools_check.py --as E012` - expect 2 claims (EXP-0031, EXP-0027)
- [x] Run `uv run check.py` - expect all PASS

---

**Implementation notes:**
- The CSV already has dates in YYYY-MM-DD format, so we don't need to parse and reformat them
- The amount needs explicit conversion to integer per the requirements
- Empty list case is automatic: when filter finds no matches, the list is empty, and `json.dumps([])` returns `"[]"`
- All logging goes to stderr automatically through the logger; nothing prints to stdout
