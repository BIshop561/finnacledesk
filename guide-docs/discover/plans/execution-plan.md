# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Changes:**
- Add `csv` import from Python standard library
- Add `Path` import from `pathlib` 
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Add `@mcp.tool()` function `get_my_expense_claims` that:
  - Takes `ctx: Context` parameter
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises error if `asker_id` is None
  - Reads `data/expense_claims.csv` using resolved path from `Path(__file__).parent.parent`
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts by `submitted_on` descending (newest first)
  - Formats dates as YYYY-MM-DD and amounts as integers
  - Logs the call at info level with asker and claim count
  - Returns JSON string of the claims list

**Location:** Add the new code after the existing `search_handbook` tool, below the comment "# Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Run

### Unit tests
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass

### Integration tests
2. `uv run tools_check.py --as E017` - must list only EXP-0033
3. `uv run tools_check.py --as E012` - must list EXP-0031 and EXP-0027 in that order
4. `uv run tools_check.py --as E999` - must show 0 claims and empty list

### Code quality
5. `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- **Will not** change `mcp_runtime.py`, `handler.py`, or any other existing files
- **Will not** modify the locked test file `tests/test_module3a.py`
- **Will not** create new data files or modify the CSV files
- **Will not** add authentication or authorization beyond the existing `_meta.asker_id` mechanism
- **Will not** add caching, pagination, or filtering options (the tool returns all of one employee's claims)
- **Will not** build the agent that decides when to call this tool (that's module 3b)
- **Will not** test through the chat page (the agent doesn't exist yet, so the chat page can't use this tool)

## Work Units

This is **one unit of work:**
- Add one tool function and its supporting code (Pydantic model, CSV reading, sorting logic) to `server.py`
- Verify it passes all tests

The work is small enough to complete in one code generation cycle.
