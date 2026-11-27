# Week 4 · LangChain & LangGraph — 4 layers, graphs, create_agent, Deep Agents, Sidekick

> 📂 **Repo files:** `4_langchain_langgraph/1_lab1.ipynb` → `5_lab5.ipynb`, `sidekick.py`, `sidekick_tools.py`, `app.py`, `slide_kit.py`, `sandbox/skills/fleet-slide/SKILL.md`. Docs: docs.langchain.com/oss/python/. Ed's warning: older 0.x LangChain material is still all over the web.

🎬 Video: [`agentic_w4.mp4`](../assets/videos/agentic_w4.mp4)

## Words decoded
| Term | Plain English | In LangGraph / LangChain |
|---|---|---|
| **Graph** | a metro map | nodes (functions) joined by edges |
| **Node** | a stop on the map | a function that reads the state and returns updates |
| **Edge** | the line between stops | which node runs next (conditional = based on state) |
| **State** | the current situation | a `TypedDict` passed between nodes |
| **Reducer** | combines two values into one | e.g. `add_messages` appends |
| **Checkpoint** | a save point in a game | state snapshot after each super-step |
| **Middleware** | something in the middle | hooks around model/tool calls |
| **Harness** | straps that control a horse | planning + files + sub-agents around an agent |

## The 4 layers
![LangChain layers](../assets/gifs/08_langchain_layers.png)

| Layer | Package | You control |
|---|---|---|
| 1. Building blocks | `langchain-core` + `langchain-openai` | everything |
| 2. Orchestration | `langgraph` | the control flow |
| 3. Agent | `langchain` (`create_agent`) | model, tools, prompt |
| 4. Harness | `deepagents` (`create_deep_agent`) | your intent |

## Day 1 — building blocks
```python
llm = ChatOpenAI(model="gpt-5.4-mini")
reply = llm.invoke("In 1 sentence, what does it mean for an AI Agent to be autonomous")

@tool
def get_share_price(symbol: str) -> float:
    """Return the current share price for a given ticker symbol."""
    ...

llm_with_tools = llm.bind_tools([get_share_price])
response = llm_with_tools.invoke("What is the share price of Amazon?")
response.tool_calls
structured_llm = llm.with_structured_output(Company)
```

## Day 2 — LangGraph: five steps to a graph
![LangGraph](../assets/gifs/07_langgraph.gif)
```python
class State(TypedDict):
    messages: Annotated[list, add_messages]   # APPEND
    spanish: str                              # OVERWRITE

builder = StateGraph(State)
builder.add_node("chatbot", chatbot_node)
builder.add_node("tools", ToolNode(tools))
builder.add_node("translator", translator_node)
builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition, {"tools": "tools", END: "translator"})
builder.add_edge("tools", "chatbot")
builder.add_edge("translator", END)
graph = builder.compile(checkpointer=MemorySaver())
config = {"configurable": {"thread_id": "conversation-1"}}
```
- Without a checkpointer, each `invoke` forgets. Durable: `SqliteSaver.from_conn_string("memory.db")`.
- Time travel: `graph.get_state_history(config)` + resume from a `checkpoint_id`.
- Draw: `graph.get_graph().draw_mermaid_png()`. Trace with LangSmith env vars.

## Day 3 — `create_agent` (Layer 3)
```python
agent = create_agent(
    model="openai:gpt-5.4-mini",
    tools=[get_weather, get_population],
    system_prompt="You are a travel assistant. Use your tools to answer questions about cities.",
    checkpointer=MemorySaver(), response_format=CityReport, middleware=[log_tool_calls])

@wrap_tool_call
def log_tool_calls(request, handler):
    call = request.tool_call
    print(f"  [middleware] calling {call['name']} with {call['args']}")
    return handler(request)
```
`create_agent` returns a compiled LangGraph graph. Ready-made middleware: Summarization, PII, retry, call limits, HumanInTheLoop, TodoList. MCP via `MultiServerMCPClient` (Playwright).

## Day 4 — Deep Agents (Layer 4)
Planning tool + filesystem + sub-agents (`task` tool).
```python
lead = create_deep_agent(model=model, tools=[search], system_prompt=overall_instructions,
                         subagents=[research_subagent],
                         backend=FilesystemBackend(root_dir=sandbox, virtual_mode=True))
```
Agent Skills: `SKILL.md` folders, loaded by progressive disclosure.

## Day 5 — Project: the Sidekick
![Sidekick](../assets/gifs/09_sidekick.gif)
```python
middleware=[
    TolerateToolErrors(), TodoListMiddleware(), PIIMiddleware("email"),
    PIIMiddleware("credit_card", apply_to_tool_results=True),
    ModelCallLimitMiddleware(run_limit=30),
    HumanInTheLoopMiddleware(interrupt_on={"send_push_notification": True, "request_human_help": True}),
]

class EvaluatorOutput(BaseModel):
    feedback: str
    success_criteria_met: bool
    user_input_needed: bool
```
Loop: worker → (interrupt → approval) → evaluate → stop if met / needs user / 3 attempts, else feedback. Resume: `Command(resume={"decisions": [{"type": "approve"}]})`.

## ✅ Syntax to remember
| Syntax | What it does |
|---|---|
| `llm.invoke` / `stream` / `ainvoke` | call a model |
| `llm.bind_tools([...])` → `response.tool_calls` | tools |
| `llm.with_structured_output(Model)` | Pydantic back |
| `StateGraph(State)` → `add_node` → `add_edge` / `add_conditional_edges` → `compile()` | build a graph |
| `ToolNode(tools)`, `tools_condition`, `START`, `END` | prebuilt pieces |
| `compile(checkpointer=MemorySaver())` + `thread_id` | memory |
| `create_agent(...)` / `create_deep_agent(...)` | Layer 3 / 4 |

> 🧠 **Memory trick (mine):** S-B-N-E-C — State, Builder, Nodes, Edges, Compile. Sidekick = Worker, Evaluator, Try again.
