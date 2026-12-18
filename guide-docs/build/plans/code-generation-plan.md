# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up retry decorator and error tracking
- [x] Add a list to collect error messages from failed attempts
- [x] Add tenacity retry decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Configure retry to only trigger on network/HTTP errors (503, 429, timeouts, connection errors)

### Step 2: Track timing
- [x] Record start time using `time.time()` at the beginning of the function
- [x] Ensure duration calculation includes all retry attempts

### Step 3: Set up attempt logging
- [x] Add attempt counter that increments on each call
- [x] Log each attempt at INFO level with attempt number

### Step 4: Create Gemini client and make the call
- [x] Create `genai.Client` with `api_key=os.getenv("GEMINI_API_KEY")`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`

### Step 5: Extract and validate the response
- [x] Get the response text using `response.text`
- [x] Check if text is empty or None, raise `GeminiAPIError("Gemini returned empty response")` if so
- [x] Extract token counts from `response.usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`

### Step 6: Calculate duration and return result
- [x] Calculate duration as `time.time() - start_time`
- [x] Return dict with `reply`, `usage_metadata`, and `duration`

### Step 7: Handle retry exhaustion
- [x] Catch all exceptions during retries and collect error messages
- [x] After 3 failed attempts, raise `GeminiAPIError` with all collected error messages
- [x] Format the error message to include all attempts: "Failed after 3 attempts: [attempt 1 error]; [attempt 2 error]; [attempt 3 error]"

## Technical Notes

**Retry mechanism:** Tenacity's `@retry` decorator will automatically handle the retry logic. We need to ensure exceptions that shouldn't be retried (like authentication errors) are not caught by the retry mechanism. We'll wrap the decorator to only retry specific exception types.

**Error collection:** Since tenacity handles the retry loop, we need to use `before_sleep` or `retry_error_callback` to collect errors, or implement a custom retry wrapper. For simplicity, we'll use a manual retry approach with a loop and exception handling.

**Logging:** Each attempt should be logged before making the call, so if it fails, we know which attempt failed.

**Empty response:** The check for empty response happens after a successful API call (no network error), so it won't trigger retries.

## Expected Outcome

After completing all steps, `call_gemini()` will:
- Successfully call Gemini with the correct parameters
- Return accurate token counts read from the response
- Retry up to 3 times on temporary failures with exponential backoff
- Log every attempt for visibility
- Raise detailed errors when all attempts fail
- Keep the API key secure (never logged or printed)
- Pass all tests in `tests/test_module1.py`
