# ⭐ Syntax cheat-sheet — Agentic AI

Learn in this order: the **raw loop** → **one framework deeply** (OpenAI Agents SDK) → **MCP**. The rest are "the same 5 steps with different spelling".

## 0. The one mental model
> **agent = LLM + tools + loop + (memory) + (guardrails / evaluator)**

## 1. Raw OpenAI API — the loop to write from memory
```python
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)
client = OpenAI()

def add(a: float, b: float) -> float:
    return a + b

tools = [{"type": "function", "function": {
    "name": "add", "description": "Add two numbers",
    "parameters": {"type": "object", "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                   "required": ["a", "b"], "additionalProperties": False}}}]
TOOLS = {"add": add}   # safer than globals()

def run(messages):
    response = client.chat.completions.create(model="gpt-5.4-mini", messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        msg = response.choices[0].message
        messages.append(msg)
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            result = TOOLS[call.function.name](**args)
            messages.append({"role": "tool", "content": json.dumps(result), "tool_call_id": call.id})
        response = client.chat.completions.create(model="gpt-5.4-mini", messages=messages, tools=tools)
    return response.choices[0].message.content
```
*(My condensed version of the Week 1 pattern; the course uses `globals().get(tool_name)`.)*

## 2. OpenAI Agents SDK (Weeks 2 & 6)
```python
@function_tool
def add(a: float, b: float) -> float:
    """Add two numbers"""
    return a + b

agent = Agent(name="Calculator", instructions="Use your tools.", model="gpt-5.4-mini",
              tools=[add, helper.as_tool(tool_name="helper", tool_description="...")],
              handoffs=[], output_type=Answer,
              model_settings=ModelSettings(tool_choice="required"), mcp_servers=[])
with trace("my run"):
    result = await Runner.run(agent, "What is 2+3?", session=SQLiteSession("user-1"), max_turns=20)
```
Package: `openai-agents` (not `agents`). Parallel: `asyncio.gather(...)`.

## 3. CrewAI (Week 3)
```python
@CrewBase
class MyCrew():
    @agent
    def researcher(self) -> Agent:
        return Agent(config=self.agents_config['researcher'], tools=[SerperDevTool()])
    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config['research_task'])
    @crew
    def crew(self) -> Crew:
        return Crew(agents=self.agents, tasks=self.tasks, process=Process.sequential, verbose=True)

MyCrew().crew().kickoff(inputs={"topic": "AI agents"})
```

## 4. LangGraph & LangChain (Week 4)
```python
builder = StateGraph(State)
builder.add_node("chatbot", lambda s: {"messages": [llm.bind_tools(tools).invoke(s["messages"])]})
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", "chatbot")
graph = builder.compile(checkpointer=MemorySaver())

agent = create_agent(model="openai:gpt-5.4-mini", tools=tools, system_prompt="...")
```

## 5. The 5 steps in other frameworks (Week 5)
| Framework | Agent | Run |
|---|---|---|
| Google ADK | `LlmAgent(model=, name=, instruction=, tools=)` | `InMemoryRunner(agent=).run_debug(msg)` |
| AWS Strands | `Agent(model=OpenAIModel(...), system_prompt=, tools=)` | `await agent.invoke_async(msg)` |
| Pydantic AI | `Agent("openai-chat:gpt-5.4-mini", instructions=, tools=)` | `await agent.run(msg)` |
| MAF | `Agent(client=OpenAIChatClient(model=), instructions=)` | `await agent.run(msg)` |
| Agno | `Agent(model=OpenAIChat(id=), instructions=)` | `await agent.arun(input=msg)` |
| Mastra (TS) | `new Agent({id, name, instructions, model})` | `await agent.generate(msg)` |

System-prompt words: `instructions` (most), `instruction` (ADK!), `system_prompt` (Strands, LangChain), role/goal/backstory (CrewAI).

## 6. MCP (Week 6)
```python
async with MCPServerStdio(params={"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", path]},
                          client_session_timeout_seconds=60) as fs:
    agent = Agent(name="a", instructions="...", model="gpt-5.4-mini", mcp_servers=[fs])

mcp = FastMCP("my_server")
@mcp.tool()
async def get_balance(name: str) -> float:
    """Get the cash balance of the given account name."""
mcp.run(transport="stdio")
```

## 7. Python you need
`async`/`await`/`asyncio.gather`, `async with`, `async for`, Pydantic `BaseModel` + `Field`, type hints, docstrings, `json.loads`/`dumps`, `os.getenv`, `fn(**args)`.

> 🧠 **Memory trick (mine):** to read any framework, find M-I-T-R: Model, Instructions, Tools, Runner.
