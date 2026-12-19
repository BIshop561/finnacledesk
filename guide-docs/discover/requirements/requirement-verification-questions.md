# Requirements Verification Questions: Module 3b

## Questions

### Q1: Staff ID pattern matching
The guard needs to find staff IDs in messages. Should it:

**Options:**
A. Match only exact format `E\d{3}` (E followed by exactly 3 digits)
B. Match `E\d+` (E followed by one or more digits)
C. Match both uppercase and lowercase: `[Ee]\d{3}`
D. Other (please describe)

**Recommended:** C — The task says "people may type them in lower case too (e012)", and the test checks both "E012" and "e012".

[Answer]:C

---

### Q2: Refusal message tone
When the guard refuses a message, what tone should the title and reason use?

**Options:**
A. Technical: "Invalid request: Cross-employee data access not permitted"
B. Friendly but firm: "I can only show you your own claims" / "You asked about E012's data, but I can only show you your own information."
C. Apologetic: "Sorry, I'm not allowed to show that" / "I apologize, but that information is not available."
D. Other (please describe)

**Recommended:** B — Finance systems need clear boundaries, and a friendly tone helps the employee understand the rule without feeling scolded.

[Answer]:B

---

### Q3: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
A. Only the minimum: `conversation` (list of Content), `steps`, `reply`
B. All returned fields: `conversation`, `steps`, `reply`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
C. Separate tracking fields: `conversation`, `ai_call_count`, `model_responses`, `tool_call_results`, `steps_list`
D. Other (please describe)

**Recommended:** B — Keep the state shape close to what `answer()` returns, so the final step just returns the state. Accumulate counters (ai_calls, tokens) and lists (steps, tool_results) as the agent runs.

[Answer]:B

---

### Q4: Edge routing logic
After the model step, when should the edge go to the tool step vs END?

**Options:**
A. Go to tool step if `tool_calls` is non-empty AND `ai_calls < MAX_AI_CALLS`; otherwise END
B. Go to tool step if `tool_calls` is non-empty; otherwise END (ignore the limit in the edge, enforce it in the model step)
C. Always go to tool step; let the tool step decide if there's work
D. Other (please describe)

**Recommended:** A — The edge routing is the natural place to check both conditions: "Does the model want tools?" and "Have we hit the limit?" If either says no, the conversation ends.

[Answer]:A

---

### Q5: What happens when the agent hits the 4-call limit?
If the model asks for a tool on the 4th call, should the agent:

**Options:**
A. Call the tool, then stop (5 steps total: ai, tool, ai, tool, ai with no more tools allowed)
B. Stop immediately without calling the tool (4 steps: ai, tool, ai, tool)
C. Make the 4th AI call, and if it asks for tools, refuse them and return whatever text it gave (if any)
D. Other (please describe)

**Recommended:** C — The limit is "4 AI calls", so the 4th call is allowed. If it asks for tools, we've hit the limit, so we return what we have (possibly empty text). This is what the test expects: `model.calls <= 4`.

[Answer]:A

---

### Q6: Empty reply handling
If the agent stops after 4 AI calls and the model's last response has no text (only tool calls), what should `reply` be?

**Options:**
A. Return `""` (empty string, let handler.py replace it with FINANCE_TEAM_REPLY)
B. Return a default message: "I couldn't complete that request. Please contact the Finance team."
C. Return the last non-empty text from earlier in the conversation
D. Other (please describe)

**Recommended:** A — The test says the reply is `""` when stopped at the limit, and `handler.py` already replaces empty replies with FINANCE_TEAM_REPLY. Keep the agent simple.

[Answer]:B

---

## Assumptions

1. **Staff ID format:** Staff IDs are always one letter E followed by digits, case-insensitive when typed by users (E012, e012, E12, e12 are all staff IDs).

2. **Multiple IDs in one message:** If a message mentions multiple staff IDs and any of them is not the asker's, refuse the message. The guard doesn't need to list all the IDs found; one refusal is enough.

3. **Partial matches:** "E01" or "E12" are valid staff IDs if they exist in the system. The guard pattern matches the format, not whether the employee exists (that's handler.py's job).

4. **LangGraph compilation:** The StateGraph is compiled once per call to `answer()`, not globally. Each message gets a fresh graph instance.

5. **Tool call order:** When the model asks for multiple tools in one response, call them in the order they appear, and return all results together in one `tool_reply()`.

6. **Token accumulation:** Each AI call's `usage_metadata` has input_tokens, output_tokens, and total_tokens. Sum input_tokens across calls, sum output_tokens across calls, and sum total_tokens across calls.

7. **Steps order:** Append to the `steps` list as events happen: ai_step() after each model call, tool_step() after each tool call. The order in the list is the order they happened.

8. **Conversation history:** The agent starts with the user's message as one Content object. After each AI call, append the model's Content to the conversation. After tool calls, append the tool_reply() Content. This builds the conversation Gemini expects.

9. **Error handling:** If a tool call fails (raises an exception), `call_tool()` returns the exception, and `tool_reply()` sends it to Gemini as an error. The agent doesn't stop; it lets the model try to recover or give up.

---

Please fill in your answers in the `[Answer]:` lines above.
