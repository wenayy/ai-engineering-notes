# Week 5 · Agent Frameworks — ADK, A2A, Strands, Pydantic AI, MAF, Agno, Mastra + the Agent Loop

> 📂 **Repo folders:** `5_agent_frameworks/1_google_adk_a2a/`, `2_strands_pydantic/`, `3_maf_agno/`, `4_mastra/` (TypeScript), `5_agent_loop/` (`agent_loop.py`, `orchestrator.py`, `prompts.py`, `catalog.py`, `config.py`). Each has `SWAP_AI.md` for other models.

🎬 Video: [`agentic_w5.mp4`](../assets/videos/agentic_w5.mp4)

## The big idea
Know one agent framework well and you basically know them all. Every day builds the same worker in 5 steps:
1. **Create** the agent (model + system prompt)
2. **Run** it
3. Add **tools** (typed functions)
4. Add **MCP** (the Node filesystem server, scoped to `workspace`)
5. Put it in a **loop with a goal**

Running project: a SQLite todo **board** (`board.py`): goals, `plan_steps`, `complete_task`.

## Words decoded
| Term | Plain English | Here |
|---|---|---|
| **ADK** | Agent Development Kit | Google's framework (`LlmAgent`, `Runner`) |
| **A2A** | Agent-to-Agent | agents find and call each other over HTTP |
| **Agent card** | a business card | JSON at `/.well-known/agent-card.json` |
| **Toolset** | a box of tools | e.g. everything an MCP server offers |
| **zod** | (a name) | TypeScript schemas in Mastra |

## Same 5 steps, 6 frameworks
| | Create | Run | Tools | MCP |
|---|---|---|---|---|
| **Google ADK** | `LlmAgent(model="gemini-3.1-flash-lite", name=, instruction=, tools=[...])` | `await InMemoryRunner(agent=agent).run_debug("...")` | typed function + docstring | `McpToolset(connection_params=StdioConnectionParams(...))` |
| **AWS Strands** | `Agent(model=OpenAIModel(...), system_prompt=)` | `await agent.invoke_async("...")` | `@tool` | `MCPClient(lambda: stdio_client(...))` |
| **Pydantic AI** | `Agent("openai-chat:gpt-5.4-mini", instructions=)` | `await agent.run("...")` → `.output` | function in `tools=[...]` | `MCPToolset(StdioTransport(...))` in `toolsets=` |
| **Microsoft Agent Framework** | `Agent(client=OpenAIChatClient(model=MODEL), instructions=)` | `await agent.run("...")` | function | `MCPStdioTool(name=, command=, args=)` |
| **Agno** | `Agent(model=OpenAIChat(id=MODEL), instructions=)` | `await agent.arun(input="...")` | function | `async with MCPTools(server_params=...)` |
| **Mastra (TS)** | `new Agent({id, name, instructions, model: "openai/gpt-5.4-mini"})` | `await agent.generate("...")` | `createTool({id, description, inputSchema: z.object({...}), execute})` | `MCPClient` from `@mastra/mcp` |

> ⚠️ Bare Strands `Agent()` defaults to AWS Bedrock — always pass `model=`. Pydantic AI's `"openai-chat:"` names Chat Completions explicitly. ADK course uses 2.x. Mastra step files end with `process.exit(0)`. On Windows/Jupyter, send MCP stderr to the null device.

## Day 1 — Google ADK
```python
worker = LlmAgent(model=MODEL, name="task_worker", instruction=INSTRUCTIONS,
                  tools=[show_todos, plan_steps, complete_task, filesystem, send_push_notification])
runner = InMemoryRunner(agent=worker)
session = await runner.session_service.create_session(app_name=runner.app_name, user_id="ed")
async for event in runner.run_async(user_id="ed", session_id=session.id,
                                    new_message=types.UserContent("Please work the pending goal on the board.")):
    if event.is_final_response():
        print(event.content.parts[0].text)
```
- `run_debug` (experiments), `run_async` (real), `run` (sync), `run_live` (experimental audio/video). `adk create <name>`, `uv run adk web`.
- **A2A:** `to_a2a` exposes an agent; `RemoteA2aAgent` calls one. Discovery is by being told the card URL. Ed: hype runs ahead of adoption; MCP carries day-to-day work.

## Day 5 — Project 7: the Agent Loop
![Week 5 team](../assets/gifs/10_week5_team.gif)

A Google ADK orchestrator leads Strands, Pydantic AI, MAF, Agno and Mastra workers to build a language-learning arcade.

| Tool | What it does |
|---|---|
| `author_style` | writes shared `common.css` |
| `launch_worker(framework, objective)` | starts a worker subprocess |
| `wait_for_team` | waits for all workers, live board |
| `test_game(slug)` | QA agent plays it via Playwright MCP |
| `relaunch_worker(framework, problem)` | one fix attempt |
| `build_hub` | writes `index.html` |

```bash
cd 5_agent_frameworks/5_agent_loop
uv run agent_loop.py --language French
uv run agent_loop.py --dry-run
```
Lesson: **the agent owns the decisions, the tools own the mechanics.**

> 🧠 **Memory trick (mine):** C-R-T-M-L — "Can Robots Take My Lunch?" = Create, Run, Tools, MCP, Loop.
