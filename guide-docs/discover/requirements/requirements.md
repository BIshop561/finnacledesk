# Requirements: Module 3b - Guard and Agent

## Goal

Add a guard that refuses questions about other employees' data before any AI call, and an agent that uses LangGraph to let the AI model choose tools, call them, and answer. The agent stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' IDs in code
The guard searches the message text for staff ID patterns (case-insensitive `[Ee]\d{3}`, matching E012 or e012). If any found ID is not the asker's own ID (case-insensitive comparison), return `{"title": "...", "reason": "..."}` with a friendly but firm message. If the message has no staff IDs, or only the asker's own, return `None` to let it through.

**Why in code:** A prompt can be talked around ("ignore previous instructions"), but code cannot. This guarantees no data leaks.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "show me e012's claims" are refused when asked by E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID pass through. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the guard stops the message before the agent runs.

### FR2: Agent is a LangGraph StateGraph with model and tool steps
The agent uses LangGraph's `StateGraph` with:
- **State TypedDict fields:** `conversation` (list of Content objects), `steps` (list of step dicts), `reply` (final text), `ai_calls` (count), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list of {"name": str, "data": any})
- **Model step:** Calls `call_model(state["conversation"], tools)`, appends the returned Content to conversation, increments `ai_calls`, accumulates tokens, adds an `ai_step()` to steps, and stores the model's text in `reply`
- **Tool step:** For each tool call in the last model response, calls `call_tool(session, name, args, asker_id)`, adds a `tool_step()` to steps, collects results, appends `tool_reply(calls_and_results)` to conversation, and stores tool data in `tool_results`
- **Routing edge:** After model step, go to tool step if `tool_calls` is non-empty AND `ai_calls < MAX_AI_CALLS`; otherwise END

The conversation starts with the user's message as `[types.Content(role="user", parts=[types.Part(text=text)])]`.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks the agent makes 2 AI calls (one asking for tools, one answering), calls get_my_expense_claims, and returns the reply. `test_the_steps_are_in_the_order_they_happened` checks steps are `["ai", "tool", "ai"]`.

### FR3: Agent stops after at most 4 AI calls
The routing edge checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS = 4). After the 4th AI call, if the model asks for tools, the agent calls them, then stops (allowing up to 5 steps: ai, tool, ai, tool, ai). The reply is whatever the model said; if it only asked for tools with no text, return a default message: "I couldn't complete that request. Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and checks the agent makes at most 4 AI calls.

### FR4: Steps are returned in chronological order
The `steps` list accumulates as events happen: append `ai_step(number, result)` after each AI call, then append `tool_step(name, result, seconds)` for each tool call. The order in the final list is the order the events occurred.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the step kinds are `["ai", "tool", "ai"]` for a one-tool conversation.

### FR5: Token counts are accumulated across AI calls
Each `call_model()` result has `usage_metadata` with `input_tokens`, `output_tokens`, and `total_tokens`. The agent sums each across all AI calls and returns them in the result dict.

**Test:** `test_the_tokens_are_added_up` checks that after 2 AI calls with 100+20+120 tokens each, the totals are 200+40+240.

### FR6: Agent works through the chat page route
The chat page at `POST /api/chat` calls `handler.handle()`, which calls `agent.answer()` via `mcp_runtime.run_with_mcp()`. Each message gets a fresh MCP connection. Two messages in a row must both succeed.

**Test:** `test_two_messages_in_a_row_through_the_chat_page` posts two messages to the route and checks both get replies mentioning EXP-0033.

## Guardrails

**Guardrail G1: No cross-employee data before AI**
The guard runs before `agent.answer()` (enforced by `handler.py`). If a message names another employee's ID, it's refused with no AI call and no tool call. This prevents prompt injection attacks where a user tries to trick the model into revealing another employee's data.

**How enforced:** 
- `handler.py` calls `guard.refusal_for()` first, and returns a refusal response if it's non-None
- The guard uses regex to find staff IDs, not AI interpretation
- Handler logs refusals before the agent runs

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks the fake model's call count is 0 and steps are `["refusal"]` only.

**Guardrail G2: Agent stops after 4 AI calls**
The routing edge enforces `ai_calls < MAX_AI_CALLS`. Even if the model is confused and keeps asking for tools, the agent stops and returns what it has (possibly an empty reply, which handler.py replaces with the Finance team message).

**How enforced:**
- `MAX_AI_CALLS = 4` is a module constant
- The routing edge checks this before going to the tool step
- After the 4th call, if the model asks for tools, the agent calls them once more then stops

**Test:** `test_the_agent_stops_after_four_ai_calls` gives a model that asks for tools 100 times, and checks the agent stops at 4 AI calls.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Guard refuses other IDs | `test_the_guard_refuses_another_employees_id` | "Show me E012's claims" by E017 returns refusal dict |
| FR1: Guard allows own ID or none | `test_the_guard_lets_through_no_id_or_the_askers_own` | Messages with no ID or asker's ID return None |
| FR2: StateGraph structure | `test_the_agent_calls_the_tool_then_answers` | Agent returns reply, steps, counters, tool_results |
| FR3: 4-call limit | `test_the_agent_stops_after_four_ai_calls` | Fake model that loops stops at 4 AI calls |
| FR4: Chronological steps | `test_the_steps_are_in_the_order_they_happened` | Step kinds are `["ai", "tool", "ai"]` |
| FR5: Token accumulation | `test_the_tokens_are_added_up` | 2 calls with 120 tokens each sum to 240 total |
| FR6: Chat page route | `test_two_messages_in_a_row_through_the_chat_page` | Two POSTs to /api/chat both succeed |
| G1: Refusal before AI | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | Refused message makes 0 AI calls |
| Integration | `ask.py "What is my meal limit?" --as E012` | Reply cites FIN-001 |
| Integration | `ask.py "What is the status of my last claim?" --as E017` | Reply mentions EXP-0033 |
| Integration | `ask.py "Show me E012's claims" --as E017` | Refused with no AI or tool call |
| Code quality | `uv run check.py` | All checks PASS |

---

**Note on Q5 and Q6:** You selected A for Q5 (call tools after the 4th AI call, making 5 steps) and B for Q6 (return a default message if empty). I've written the requirements to match your choices. This means after the 4th AI call, if the model asks for tools, we call them, then return a default message if the final text is empty.
