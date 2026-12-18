# Test Report - Module 1: The Gemini Call

## Unit Tests

**Command:** `uv run pytest tests/test_module1.py`

**Result:** All tests passed (6 passed, 1 skipped)

```
......s                                                                  [100%]
6 passed, 1 skipped in 4.41s
```

**Tests passed:**
- `test_it_returns_the_answer` - Gemini's reply text is returned correctly
- `test_it_returns_the_real_token_counts` - Token counts extracted accurately from usage_metadata
- `test_it_sends_the_question_and_the_instruction` - Model, contents, and config passed correctly
- `test_it_reports_how_long_the_call_took` - Duration returned as a non-negative number
- `test_a_failure_is_retried` - Single failure triggers retry and succeeds on attempt 2
- `test_it_gives_up_after_three_attempts` - After 3 failures, GeminiAPIError is raised

**Test skipped:**
- `test_live_gemini_answers` - Live test only runs with RUN_LIVE=1

## CLI Test

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** Success - Reply received with real token counts

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and internal support questions. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.68,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 1.68
  }
}
```

**Observations:**
- Reply text received and meaningful
- Token counts are real positive integers (44 input, 38 output, 82 total)
- Duration tracked (1.68 seconds)
- Log shows "Gemini call attempt 1" indicating logging works

## Full Validation

**Command:** `uv run check.py`

**Result:** All 7 checks passed

```
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks passed:**
1. All .env settings have values
2. GET / returns the chat page
3. GET /api/employees returns staff list
4. POST /api/chat returns reply, steps, usage
5. Gemini answers test question
6. LangSmith tracing is configured
7. handle() returns a reply

## Summary

The implementation successfully:
- Calls Gemini with correct parameters (model, contents, config)
- Returns accurate token counts from usage_metadata (not estimated)
- Handles retries with exponential backoff (up to 3 attempts)
- Logs every attempt at INFO level
- Raises detailed GeminiAPIError when all attempts fail
- Integrates correctly with handler.py and the chat endpoint
- Works through both ask.py CLI and POST /api/chat
- Keeps API key secure (read from .env, never logged)
