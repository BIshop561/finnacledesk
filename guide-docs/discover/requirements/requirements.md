# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` to send a question to Google's Gemini API and return the answer with accurate token counts and timing information. The function must handle temporary failures with automatic retries and provide detailed error information when all attempts fail.

## Functional Requirements

### FR1: Call Gemini with correct parameters
The function must create a Gemini client using the API key from the `.env` file and call `generate_content()` with:
- `model=MODEL_NAME` (the given constant)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** Unit test `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are passed correctly.

### FR2: Return accurate token counts
The function must read three token counts from the Gemini response's `usage_metadata` and return them as a dict:
- `input_tokens` from `prompt_token_count`
- `output_tokens` from `candidates_token_count`
- `total_tokens` from `total_token_count`

These numbers drive LangSmith's cost tracking, so they must come directly from Gemini, never estimated or invented.

**Test:** Unit test `test_it_returns_the_real_token_counts` checks the returned dict has the exact values from the response. Live test with real Gemini verifies tokens are above zero.

### FR3: Return the reply text
The function must extract the text from Gemini's response and return it in the `reply` field. If the response is valid but contains empty text, raise `GeminiAPIError("Gemini returned empty response")` because an answer with no content is not useful to the help desk.

**Test:** Unit test `test_it_returns_the_answer` checks that the response text is returned. Manual test with `ask.py` will show a real answer.

### FR4: Return call duration
The function must measure and return the total time taken for the call, including any retry waits, in seconds as a float.

**Test:** Unit test `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number. Manual observation during retries will show longer durations.

### FR5: Retry on temporary failures
If the Gemini call fails with a network error, rate limit error (429), or server overload (503), the function must retry up to 3 attempts total, waiting longer between each attempt (exponential backoff: 1s, 2s, 4s). Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

Authentication errors (401) and bad requests (400) should not retry since they won't fix themselves.

**Test:** Unit test `test_a_failure_is_retried` verifies a single failure is retried and succeeds on attempt 2. Unit test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR6: Log all attempts
The function must log every Gemini call attempt at INFO level, including the first one and any retries. The log should show attempt numbers so the student can track what's happening (e.g., "Gemini call attempt 1", "Gemini call attempt 2").

**Test:** Manual observation of logs during test runs and when retries happen.

### FR7: Detailed error on failure
If all 3 attempts fail, raise `GeminiAPIError` with a message that includes all error messages from all attempts. This gives complete troubleshooting information.

**Test:** Unit test `test_it_gives_up_after_three_attempts` checks that `GeminiAPIError` is raised. The error message content will be verified during manual testing.

## Guardrails

### G1: API key security
The function must read the API key from the environment using `os.getenv("GEMINI_API_KEY")`. The key must never be printed to logs, written to any file, or included in error messages.

**How enforced:** Use `os.getenv()` only. The logger is already configured to suppress httpx debug logs that might contain headers. Never log the client initialization parameters.

**Test:** Code review confirms `os.getenv()` is used. The key check command on staged files at Finish will confirm no key literals are in code: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

### G2: Preserve existing code
The function must not modify:
- The `@traceable` decorator line
- Any other functions or constants in `gemini_client.py`
- The given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
- The locked test file `tests/test_module1.py`

**How enforced:** Only the body of `call_gemini()` will be written (the lines inside the function, replacing the `raise NotImplementedError`).

**Test:** Code review and git diff will show only `gemini_client.py` changed, only inside `call_gemini()`.

### G3: Library versions unchanged
The function must use the library versions specified in `pyproject.toml` without modification. No new dependencies may be added.

**How enforced:** Do not edit `pyproject.toml`. Use only the already-imported libraries: `genai`, `types`, `tenacity`, `os`, `time`, `logging`.

**Test:** Git diff will show `pyproject.toml` is unchanged.

## Summary

This module adds reliable AI calling to FinnacleDesk. The `call_gemini()` function will send questions to Gemini, handle temporary failures automatically, and return accurate token counts for cost tracking. The implementation keeps the API key secure, logs operations for learning, and provides detailed error information when needed.
