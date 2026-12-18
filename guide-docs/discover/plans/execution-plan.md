# Execution Plan - Module 1: The Gemini Call

## Files to change

### 1. `gemini_client.py` (modify)
Fill the body of the `call_gemini()` function (currently just raises `NotImplementedError`). This is the only application code file that changes in this module.

**Changes:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Add retry decorator using tenacity
- Add logging for each attempt
- Create Gemini client with API key from environment
- Call `generate_content()` with the required parameters
- Extract and return reply text, token counts, and duration
- Handle empty responses by raising `GeminiAPIError`
- Collect all error messages if all retries fail

**Lines affected:** Approximately lines 32-42 (inside the function body only)

## Tests to write

No new test files. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies reply text is returned
- `test_it_returns_the_real_token_counts` - verifies token counts are read correctly
- `test_it_sends_the_question_and_the_instruction` - verifies parameters are passed to Gemini
- `test_it_reports_how_long_the_call_took` - verifies duration is returned
- `test_a_failure_is_retried` - verifies retry behavior on failure
- `test_it_gives_up_after_three_attempts` - verifies 3 attempts max
- `test_live_gemini_answers` - verifies real Gemini integration (skipped unless RUN_LIVE=1)

All these tests must pass after implementation.

## Verification steps

After implementation, run in this order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except the live test (skipped)
   - Verifies the function works with the fake Gemini client

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with reply text and usage showing real token counts > 0
   - Verifies the function works with real Gemini API

3. **Full validation:** `uv run check.py`
   - Expected: All 7 checks PASS
   - Verifies the entire desk works end-to-end

4. **Chat endpoint test:** Manual verification via TestClient in check.py
   - Expected: POST /api/chat returns reply, steps, and usage
   - Already covered by check.py but confirms handler integration

## What will NOT be done

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` remain unchanged
- **No changes to `tests/test_module1.py`:** This file is locked
- **No new dependencies:** Use only the libraries already in `pyproject.toml`
- **No changes to the `@traceable` decorator:** Keep it exactly as given
- **No changes to `MODEL_NAME`, `GeminiAPIError`, or imports:** Only the function body changes
- **No additional features:** No conversation history, no image handling, no prompt caching (these come in later modules)

## Implementation order

1. Add the retry decorator to `call_gemini()` with correct parameters
2. Add start time tracking
3. Add attempt counter and logging
4. Create the Gemini client with API key
5. Call `generate_content()` with model, contents, and config
6. Extract reply text and check for empty response
7. Extract token counts from `usage_metadata`
8. Calculate duration
9. Return the dict with all required fields
10. Add exception handling to collect errors for the final `GeminiAPIError`

This is one unit of work (one function implementation) that will be completed in a single code generation turn.
