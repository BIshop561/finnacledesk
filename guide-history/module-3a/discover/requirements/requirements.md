# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. The tool enforces data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Identity from system, never from the model
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk's MCP runtime sets. The tool accepts zero inputs, so the AI model has no way to name an employee. This guarantees that an employee sees only their own data, regardless of how the question is worded.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's input schema has no properties. `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify employees get only their own claims.

### FR2: Return claims filtered by employee, newest first
The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker, sorts by `submitted_on` descending (most recent first), and returns all 9 CSV fields as a JSON list of objects. When an employee has no claims, or the asker_id doesn't match any employee, return an empty list `[]`.

**Test:** `test_claims_come_newest_first` checks E012's two claims appear as EXP-0031 then EXP-0027. `test_an_unknown_employee_gets_no_claims` checks E999 gets `[]`.

### FR3: Return all claim fields in documented format
Each claim object includes: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD string), `vendor`, `category`, `amount` (integer rupees), `status`, `decided_by`, and `submitted_on` (YYYY-MM-DD string). Dates are formatted explicitly as YYYY-MM-DD, and amounts as integers.

**Test:** `test_each_claim_has_the_described_fields` checks all 8 required fields are present and `expense_date` is formatted correctly.

### FR4: Refuse calls without an asker
If `ctx.request_context.meta` has no `asker_id`, raise an error with a message that includes "asker" (such as "No asker_id in request metadata"). The MCP framework turns this into an error result.

**Test:** `test_a_call_with_no_asker_is_refused` checks the result has `isError=True` and the message mentions "asker".

### FR5: Tool description for the AI model
The tool's docstring describes what it returns (a JSON list of expense claims for the employee asking), each field and its format, and that it takes no input. This tells the model when to use the tool and how to interpret the data.

**Test:** Manual review of the docstring during code review. The test checks the input schema is empty, which forces the description to explain the tool takes no input.

## Guardrails

**Guardrail G1: No cross-employee data access**
The tool never accepts an employee ID as input. The asker comes only from `_meta`, which the desk controls. Even if the AI model attempts to pass an employee ID in the tool arguments, the empty Pydantic input model rejects the call before any code runs.

**How enforced:** 
- The Pydantic input model has zero fields
- FastMCP validates arguments against this schema
- The tool reads `asker_id` from `ctx.request_context.meta` only

**Test:** `test_the_tool_takes_no_inputs` confirms the schema prevents any input.

**Guardrail G2: Clear errors for missing identity**
When no asker is provided, the tool raises an error immediately, before reading any data. This prevents the tool from returning all claims or leaking information through error messages.

**How enforced:** The first line of the tool checks `asker_id` and raises an error if None.

**Test:** `test_a_call_with_no_asker_is_refused` checks this case fails with a clear message.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Zero inputs | `test_the_tool_takes_no_inputs` | Input schema has no properties |
| FR1: Own claims only | `test_an_employee_sees_only_their_own_claims` | E017 sees only EXP-0033 |
| FR2: Sorted newest first | `test_claims_come_newest_first` | E012's claims: EXP-0031, then EXP-0027 |
| FR2: Empty list for no claims | `test_an_unknown_employee_gets_no_claims` | E999 gets `[]` |
| FR3: All fields present | `test_each_claim_has_the_described_fields` | 8 fields exist, date format YYYY-MM-DD |
| FR4: No asker refused | `test_a_call_with_no_asker_is_refused` | Error with "asker" in message |
| All requirements | `tools_check.py --as E017` | Lists EXP-0033 only |
| All requirements | `tools_check.py --as E012` | Lists EXP-0031 and EXP-0027 |
| Code quality | `uv run check.py` | All checks PASS |

---

**Note on Q2:** You selected C (raise error for no claims), but the locked test expects `[]`. I've written the requirement to match the test, since the test cannot be changed.
