# Requirements Verification Questions: Module 3a

## Questions

### Q1: Error message specificity
When a tool call has no asker_id in _meta, what level of detail should the error message provide?

**Options:**
A. Generic message: "Request not authorized" (no implementation details)
B. Specific message: "No asker_id in request metadata" (shows what's missing)
C. Detailed message: "The asker_id field is required in _meta to identify who is requesting their claims"
D. Other (please describe)

**Recommended:** C — The error helps developers debug, and the tool is internal (not exposed to external clients).

[Answer]:B

---

### Q2: Empty result handling
When an employee has no claims (or an unknown employee_id is provided), should the tool:

**Options:**
A. Return an empty list `[]`
B. Return `null`
C. Raise an error "No claims found for this employee"
D. Other (please describe)

**Recommended:** A — An empty list is the natural result when filtering finds no matches. The test `test_an_unknown_employee_gets_no_claims` expects `[]`.

[Answer]:C

---

### Q3: CSV reading location
Where should the tool read `expense_claims.csv` from?

**Options:**
A. Relative to the server.py file: `../data/expense_claims.csv`
B. Using PROJECT_FOLDER pattern like in mcp_runtime.py: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
C. Absolute path from environment variable
D. Other (please describe)

**Recommended:** B — Explicit path resolution from the server file's location, following Python best practice for multi-file projects.

[Answer]:B

---

### Q4: Date and amount formatting in returned JSON
The CSV has dates like "2026-12-07" and amounts like "4200". Should the tool:

**Options:**
A. Return them as strings exactly as they appear in the CSV
B. Parse dates to datetime objects and amounts to floats (JSON serialization will convert them)
C. Format dates explicitly as YYYY-MM-DD strings and amounts as integers
D. Other (please describe)

**Recommended:** A — The CSV already has the correct format. Keep data as strings to avoid type conversion issues, and the description will tell the model the format.

[Answer]:C

---

### Q5: Logging level for successful calls
When the tool successfully returns claims, should it log:

**Options:**
A. Nothing (only log errors)
B. Info level: "get_my_expense_claims called by E017, returned 1 claim(s)"
C. Debug level: "get_my_expense_claims called by E017"
D. Other (please describe)

**Recommended:** B — Following the pattern from `search_handbook`, which logs at info level who called it. The claim count helps operations see usage patterns.

[Answer]:B

---

### Q6: Field inclusion in returned JSON
The CSV has 9 fields. Should the tool return:

**Options:**
A. All fields exactly as they appear in the CSV
B. All fields except decided_by (not relevant to the employee)
C. Only the fields needed by employees: claim_id, expense_date, vendor, category, amount, status, submitted_on
D. Other (please describe)

**Recommended:** A — Return all fields. The test checks for specific fields but doesn't forbid others. More data gives the model more context to answer questions.

[Answer]:A

---

## Assumptions

1. **Sort order:** "Newest first" means sorting by `submitted_on` in descending order (most recent submission at the top). This matches how employees typically want to see their claims.

2. **CSV structure:** The first row is a header, and all subsequent rows are data. The file is well-formed UTF-8.

3. **Employee ID matching:** Case-sensitive exact match between the asker_id from _meta and the employee_id column in the CSV.

4. **Tool registration:** FastMCP's `@mcp.tool()` decorator automatically registers the tool, following the same pattern as `search_handbook`.

5. **Error handling:** The tool should let CSV reading errors (file not found, malformed CSV) propagate naturally; they're configuration errors that should stop the server.

6. **Input validation:** The empty Pydantic model serves only to document that no inputs are accepted; FastMCP will enforce this schema.

---

Please fill in your answers in the `[Answer]:` lines above.
