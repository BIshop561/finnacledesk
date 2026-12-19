"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list
    steps: list
    reply: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    tool_calls: list  # Store the last model's tool calls for the edge to check
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model, update state with the response."""
    # Get available tools
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Accumulate tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update reply with the model's text
    state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools, update state with results."""
    tool_calls = state["tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        elapsed = round(time.time() - start, 2)
        
        # Add step
        state["steps"].append(make_tool_step(call.name, result, elapsed))
        
        # Store tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Append tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Routing edge: go to tools if model asked for them and we haven't hit the limit, otherwise end."""
    tool_calls = state.get("tool_calls", [])
    
    if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "reply": "",
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue)
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile
    compiled = graph.compile()
    
    # Invoke
    final_state = await compiled.ainvoke(initial_state)
    
    # Handle empty reply at limit
    if not final_state["reply"] and final_state["ai_calls"] >= MAX_AI_CALLS:
        final_state["reply"] = "I couldn't complete that request. Please contact the Finance team."
    
    # Return result (remove internal fields)
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

