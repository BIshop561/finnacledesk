# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text: str, asker_id: str)` that:
  - Uses regex `[Ee]\d{3}` to find staff ID patterns in the message text
  - Compares each found ID (case-insensitive) with the asker's ID
  - Returns `{"title": "...", "reason": "..."}` if any non-matching ID is found
  - Returns `None` if no IDs found or only the asker's own ID

**Location:** Replace the `raise NotImplementedError` in the existing function

### 2. `agent.py`
**Changes:**
- Import from `langgraph.graph import StateGraph, END`
- Import `TypedDict` for state type
- Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai`
- Define `AgentState` TypedDict with fields: `conversation`, `steps`, `reply`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `session`, `asker_id`
- Implement `answer(session, text, asker_id)` that:
  - Creates a StateGraph with AgentState
  - Defines `model_step(state)` node
  - Defines `tool_step(state)` node
  - Defines routing function `should_continue(state)` for the edge
  - Compiles and invokes the graph
  - Returns the final state dict (with session and asker_id removed)

**Location:** Replace the `raise NotImplementedError` in the existing function

## Tests to Run

### Unit tests
1. `uv run pytest tests/test_module3b.py` - all 9 tests must pass

### Integration tests via ask.py
2. `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - must mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - must be refused with no AI call and no tool call

### Code quality
5. `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- **Will not** change `model_tools.py`, `handler.py`, `mcp_runtime.py`, or any other existing files
- **Will not** modify the locked test file `tests/test_module3b.py`
- **Will not** add conversation memory (storing history between messages)
- **Will not** add questions back to the user (asking for clarification)
- **Will not** add a YAML allow-list of permitted questions
- **Will not** add authentication or authorization beyond the existing guard
- **Will not** create a global graph instance (each message gets a fresh graph)
- **Will not** add error recovery beyond what tool_reply() already provides
- **Will not** add logging beyond what the existing code does
- **Will not** modify the MCP server or add new tools

## Work Units

This is **two units of work:**

### Unit 1: The guard
- Implement `refusal_for()` with regex matching and ID comparison
- Test with the guard-specific tests

### Unit 2: The agent
- Define AgentState TypedDict
- Implement `model_step()` node
- Implement `tool_step()` node  
- Implement `should_continue()` routing edge
- Build and compile the StateGraph
- Test with all agent tests and integration tests

The work is small enough to complete in one code generation cycle, but conceptually separates into two clear pieces.
