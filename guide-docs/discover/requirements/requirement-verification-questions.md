# Requirement Verification Questions - Module 1

Please answer each question by filling in the `[Answer]:` line. Choose from the options A-D, or write "Other" and describe your preference.

---

## Question 1: Error message detail in GeminiAPIError

When all 3 retry attempts fail, what information should the `GeminiAPIError` message include?

**Options:**
- A. Generic message only: "Failed to reach Gemini after 3 attempts"
- B. Include the last error from Gemini: "Failed after 3 attempts: [last error message]" **(Recommended)**
- C. Include all errors from all attempts
- D. Other (please describe)

**Why B is recommended:** Including the last error helps with troubleshooting (e.g., seeing "503 overloaded" vs "401 invalid key"), but keeps the message short. The student can see what went wrong without overwhelming detail.

[Answer]: C

---

## Question 2: Logging behavior

Should `call_gemini()` log retry attempts?

**Options:**
- A. No logging at all - silent retries
- B. Log only when a retry happens (INFO level): "Gemini call failed, retrying... (attempt N/3)" **(Recommended)**
- C. Log every attempt, including the first one
- D. Other (please describe)

**Why B is recommended:** Logging retries helps the student understand what's happening when Gemini is slow, but doesn't clutter logs during normal operation.

[Answer]:C

---

## Question 3: Empty response handling

If Gemini returns a response but with empty text, what should `call_gemini()` return?

**Options:**
- A. Return empty string "" in the reply field **(Recommended)**
- B. Raise GeminiAPIError("Gemini returned empty response")
- C. Retry the call (treating empty as a failure)
- D. Other (please describe)

**Why A is recommended:** An empty response is still a valid response from Gemini's perspective (it used tokens). The handler can decide how to present it to the user. The docstring already says `reply: the answer's text ("" if there is none)`.

[Answer]:B

---

## Question 4: Which exceptions should trigger retries?

The tests show `RuntimeError` being retried. What types of errors should trigger a retry?

**Options:**
- A. Only network/HTTP errors and rate limit errors (503, 429, timeouts) **(Recommended)**
- B. All exceptions from the Gemini client
- C. Only the specific exceptions the test shows (RuntimeError)
- D. Other (please describe)

**Why A is recommended:** Retrying makes sense for temporary issues (overload, rate limits, network glitches). Authentication errors (401) or bad requests (400) won't fix themselves with a retry.

[Answer]:A

---

## Assumptions

Based on the given files and the module prompt, I'm assuming:

1. **The function signature and return dict structure are fixed** as shown in the docstring: return `{"reply": str, "usage_metadata": dict, "duration": float}`.

2. **The @traceable decorator stays untouched** and I only fill the function body.

3. **Duration includes retry waits**: if the first call fails and we wait 1 second before retry, that wait counts in the total duration.

4. **The tests define the contract**: the fake Gemini's behavior in the tests shows what the real implementation must handle.

5. **Token counts come directly from Gemini's response**: the usage_metadata fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) are read as-is, never estimated or calculated.

If any of these assumptions are incorrect, please let me know in your answers.
