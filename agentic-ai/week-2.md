# Week 2 · OpenAI Agents SDK — Agent, Runner, tools, handoffs, guardrails, Deep Research

> 📂 **Repo files:** `2_openai/1_lab1.ipynb` → `4_lab4.ipynb`, `2_openai/deep_research/` (`research_manager.py`, `planner_agent.py`, `search_agent.py`, `writer_agent.py`, `email_agent.py`, `app.py`), `2_openai/messenger.py`. Docs: openai.github.io/openai-agents-python

🎬 Video: [`agentic_w2.mp4`](../assets/videos/agentic_w2.mp4)

## Words decoded
| Term | Plain English | In the SDK |
|---|---|---|
| **SDK** | a toolbox for builders | `openai-agents` (import `agents`) |
| **Runner** | someone who runs the race for you | `Runner.run()` runs the loop |
| **Trace** | footprints you follow afterwards | every LLM + tool call, at platform.openai.com/traces |
| **Handoff** | passing the baton | one agent passes control to another |
| **Guardrail** | the rail on a mountain road | a check that can stop the run |
| **Orchestration** | a conductor deciding who plays when | which agent runs, in what order |
| **Structured output** | filling a form, not writing an essay | a Pydantic object |

> ⚠️ `uv add openai-agents`, then `from agents import ...`. **`pip install agents` installs a different, older RL library.**

## 1. Agent + Runner + trace (Lab 1)
```python
from agents import Agent, Runner, trace, function_tool, SQLiteSession

agent = Agent(name="Jokester", instructions="You are a joke teller", model="gpt-5.4-mini")
with trace("Telling a joke"):
    result = await Runner.run(agent, "Tell a joke about Autonomous AI Agents")
print(result.final_output)
result.to_input_list()
```
- `Runner.run` is async (`await`; in `.py` use `asyncio.run(...)`).
- Streaming: `Runner.run_streamed(...)` + `async for event in result.stream_events()`, keep `raw_response_event` / `ResponseTextDeltaEvent`, print `event.data.delta`.

## 2. Tools with one decorator
```python
@function_tool
def push_tool(message: str) -> str:
    """ Send the given message to the user as a push notification """
    payload = {"user": pushover_user, "token": pushover_token, "message": message}
    result = requests.post(pushover_url, data=payload).status_code
    return f"Push sent with API status code {result}"

notifier = Agent(name="Notifier", model="gpt-5.4-mini", instructions="You notify the user upon request", tools=[push_tool])
```
Schema comes from type hints + docstring (`push_tool.params_json_schema`).

## 3. Memory: Sessions
```python
next_input = response.to_input_list() + [{"role": "user", "content": "What's my name?"}]
session = SQLiteSession("12346")   # SQLiteSession("12345", "memory.db") for a file
response = await Runner.run(agent, "Hi there. My name is Ed.", session=session)
```

## 4. Orchestration: by code vs by LLM (Lab 2, SDR project)
![Sales orchestration](../assets/gifs/04_sales_orchestration.gif)

By code (predictable):
```python
with trace("Sales selection workflow"):
    results = await asyncio.gather(Runner.run(sales_agent1, message), Runner.run(sales_agent2, message), Runner.run(sales_agent3, message))
    outputs = [result.final_output for result in results]
    best = await Runner.run(sales_picker, emails)
```
By LLM, agents as tools (control comes back):
```python
tool1 = sales_agent1.as_tool(tool_name="sales_email_writer_1", tool_description=description)
sales_manager = Agent(name="Sales Manager", instructions=instructions, tools=[tool1, tool2, tool3, send_email_tool], model=MODEL_NAME)
```
By LLM, handoffs (control passes across):
```python
sales_manager = Agent(name="Sales Manager", instructions=instructions, tools=[tool1, tool2, tool3], handoffs=[sales_sender], model=MODEL_NAME)
```
- Ed: "I am not a fan of handoffs. They seem very unreliable."
- Force a tool: `ModelSettings(tool_choice="required")`.

## 5. Other models, structured outputs, guardrails (Lab 3)
```python
gemini_client = AsyncOpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)
gemini_model = OpenAIChatCompletionsModel(model="gemini-3.1-flash-lite", openai_client=gemini_client)

class EmailReview(BaseModel):
    is_professional: bool = Field(description="Whether the email is professional and appropriate")
    number_of_sentences: int = Field(description="The number of sentences in the body of the email...")
    contains_placeholders: bool = Field(description="Whether the email contains placeholders for personalization")
checker = Agent(name="Checker", instructions="You review potential sales emails", model="gpt-5.4-mini", output_type=EmailReview)

@output_guardrail
async def email_guardrail(ctx, agent, message):
    result = await Runner.run(checker, message, context=ctx.context)
    review = result.final_output
    is_problem = review.contains_placeholders or not review.is_professional
    return GuardrailFunctionOutput(output_info={"review": review}, tripwire_triggered=is_problem)
```
> ⚠️ Input guardrails run only on the **first** agent's input; output guardrails only on the **last** agent's output. Ed calls framework guardrails "framework voodoo" — a plain separate check is simpler.

Optional extras: Sandbox Agents (`SandboxAgent`, `Manifest`, `Capabilities`, `SandboxRunConfig`), MCP teaser with Context7 via `MCPServerStreamableHttp`.

## 6. Project: Deep Research (Lab 4 + `deep_research/`)
![Deep research](../assets/gifs/05_deep_research.gif)
```python
class WebSearchItem(BaseModel):
    reason: str = Field(description="Your reasoning for why this search is important to the query.")
    query: str = Field(description="The search term to use for the web search.")

class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(description="A list of web searches to perform to best answer the query.")

search_agent = Agent(name="Search Agent", instructions=INSTRUCTIONS, tools=[WebSearchTool()],
                     model=MODEL_NAME, model_settings=ModelSettings(tool_choice="required"))
planner_agent = Agent(name="Planner Agent", instructions=INSTRUCTIONS, model=MODEL_NAME, output_type=WebSearchPlan)

async def run_searches(query):
    result = await Runner.run(planner_agent, f"Query: {query}")
    tasks = [search(item) for item in result.final_output.searches]
    return await asyncio.gather(*tasks)
```
- `ResearchManager.run()` is an async generator that `yield`s status for the Gradio UI; `gen_trace_id()` prints a trace link.
- Hosted tools (`WebSearchTool`, `FileSearchTool`, `CodeInterpreterTool`, ...) cost money (~1 cent per web search) and lock you in.

## ✅ Syntax to remember
| Syntax | What it does |
|---|---|
| `Agent(name=, instructions=, model=, tools=, handoffs=, output_type=, model_settings=)` | define an agent |
| `await Runner.run(agent, input, session=)` | run; `.final_output` |
| `with trace("name"):` | group into one trace |
| `@function_tool` | function → tool |
| `agent.as_tool(tool_name=, tool_description=)` | agent → tool |
| `ModelSettings(tool_choice="required")` | force a tool |
| `OpenAIChatCompletionsModel(model=, openai_client=AsyncOpenAI(...))` | non-OpenAI models |
| `@output_guardrail` / `GuardrailFunctionOutput(tripwire_triggered=)` | stop bad output |
| `asyncio.gather(*coroutines)` | parallel agents |

> 🧠 **Memory trick (mine):** TOOL = boomerang (comes back), HANDOFF = relay baton (never returns). Deep Research = Plan, Search, Write, Email.
