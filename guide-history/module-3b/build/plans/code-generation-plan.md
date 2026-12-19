# Code Generation Plan: Module 3b

## Steps

### Part 1: The Guard

#### Step 1: Import regex in guard.py
- [x] Add `import re` at the top of `guard.py`

#### Step 2: Implement refusal_for() function
- [x] Define regex pattern `[Ee]\d{3}` to match staff IDs (case-insensitive E followed by 3 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Convert asker_id to uppercase for comparison
- [x] For each found ID, convert to uppercase and compare with asker's ID
- [x] If any ID doesn't match the asker's, return `{"title": "I can only show you your own claims", "reason": "You asked about another employee's data, but I can only show you your own information."}`
- [x] If no non-matching IDs found, return `None`

---

### Part 2: The Agent

#### Step 3: Add imports to agent.py
- [x] Add `import time` for timing tool calls
- [x] Add `from typing import TypedDict`
- [x] Add `from langgraph.graph import StateGraph, END`
- [x] Add `from google.genai import types`
- [x] Add `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

#### Step 4: Define AgentState TypedDict
- [x] Create `AgentState` class inheriting from `TypedDict`
- [x] Add fields: `conversation: list`, `steps: list`, `reply: str`, `ai_calls: int`, `input_tokens: int`, `output_tokens: int`, `total_tokens: int`, `tool_results: list`, `session`, `asker_id: str`

#### Step 5: Define model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Get tools from session using `await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append result's Content to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add result's tokens to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Update `state["reply"]` with result's text
- [x] Store `result["tool_calls"]` in state (for the edge to check)
- [x] Return the updated state

#### Step 6: Define tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState:`
- [x] Get the tool_calls from the last model response (stored in state)
- [x] For each tool call:
  - [x] Record start time
  - [x] Call `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Calculate elapsed time
  - [x] Append `tool_step(call.name, result, elapsed)` to `state["steps"]`
  - [x] Store `{"name": call.name, "data": result}` in `state["tool_results"]`
  - [x] Collect (call, result) tuples
- [x] Create tool_reply Content from all results: `tool_reply(calls_and_results)`
- [x] Append the tool_reply Content to `state["conversation"]`
- [x] Return the updated state

#### Step 7: Define routing edge function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Get tool_calls from state (stored by model_step)
- [x] Check if `tool_calls` is non-empty AND `state["ai_calls"] < MAX_AI_CALLS`
- [x] If true, return `"tools"` (the name of the tool step node)
- [x] Otherwise, return `END`

#### Step 8: Handle empty reply at limit
- [x] In the final return of `answer()`, check if `state["reply"]` is empty string
- [x] If empty and `state["ai_calls"] >= MAX_AI_CALLS`, set reply to `"I couldn't complete that request. Please contact the Finance team."`

#### Step 9: Build the StateGraph in answer()
- [x] Create initial state dict with:
  - [x] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] `steps`: `[]`
  - [x] `reply`: `""`
  - [x] `ai_calls`: `0`
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: all `0`
  - [x] `tool_results`: `[]`
  - [x] `session`: the MCP session
  - [x] `asker_id`: the asker's ID
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model"` with `model_step` function
- [x] Add node `"tools"` with `tool_step` function
- [x] Set entry point to `"model"`
- [x] Add conditional edge from `"model"` using `should_continue` function
- [x] Add edge from `"tools"` to `"model"` (loop back)
- [x] Compile the graph

#### Step 10: Invoke the graph and return result
- [x] Invoke the compiled graph with the initial state: `await graph.ainvoke(initial_state)`
- [x] Extract the final state
- [x] Check if reply is empty and hit limit (Step 8)
- [x] Remove `session` and `asker_id` from the returned dict (they're internal)
- [x] Return the dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

#### Step 11: Run all tests
- [x] Run `uv run pytest tests/test_module3b.py` - expect 9 passed
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - expect FIN-001 cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - expect EXP-0033 mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - expect refusal with no AI/tool calls
- [x] Run `uv run check.py` - expect all PASS

---

**Implementation notes:**
- LangGraph nodes must be async functions since we're calling async helpers (`list_tools`, `call_model`, `call_tool`)
- The state flows through nodes: each node receives the current state and returns the updated state
- The routing edge is a regular function (not async) that just reads state and returns a string
- Store `tool_calls` in state so the edge can check it without parsing the conversation
- The session and asker_id need to be in state so the nodes can access them, but they're removed before returning to handler.py
