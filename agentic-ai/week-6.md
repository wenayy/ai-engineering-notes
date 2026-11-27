# Week 6 · MCP — using servers, building your own, context engineering, Autonomous Traders

> 📂 **Repo files:** `6_mcp/1_lab1.ipynb` → `5_lab5.ipynb`, `6_mcp/backend/` (`accounts.py`, `accounts_server.py`, `accounts_client.py`, `push_server.py`, `market_server.py`, `mcp_servers.py`, `traders.py`, `templates.py`, `tracers.py`, `trading_floor.py`, `api.py`), `6_mcp/demo/`, `6_mcp/frontend/`. Marketplaces: glama.ai/mcp, smithery.ai

🎬 Video: [`agentic_w6.mp4`](../assets/videos/agentic_w6.mp4)

## Words decoded
| Term | Plain English | In MCP |
|---|---|---|
| **Protocol** | agreed manners | the message format between client and server |
| **Server** | a waiter who serves you | offers tools/resources |
| **Client** | the customer | code in your agent app that talks to one server |
| **stdio** | keyboard-in, screen-out | local subprocess transport |
| **Streamable HTTP** | talking over the web | remote transport |
| **Resource** | a reference book | read-only data by URI |
| **Context engineering** | engineering what the agent sees | choosing its information sources |

## 1. Using MCP servers (Lab 1)
![MCP](../assets/gifs/11_mcp.gif)
```python
from agents.mcp import MCPServerStdio, MCPServerStreamableHttp

fetch_params = {"command": "uvx", "args": ["--with", "mcp<2", "mcp-server-fetch"]}
playwright_params = {"command": "npx", "args": ["@playwright/mcp@latest"]}
files_params = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", sandbox_path]}

async with MCPServerStdio(params=fetch_params, client_session_timeout_seconds=60) as server:
    tools = await server.list_tools()

async with MCPServerStdio(params=files_params, client_session_timeout_seconds=60) as files:
    async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=60) as browser:
        agent = Agent(name="investigator", instructions=INSTRUCTIONS, model="gpt-5.4-mini", mcp_servers=[files, browser])
        result = await Runner.run(agent, TASK, max_turns=20)

params = {"url": "https://mcp.context7.com/mcp", "timeout": 60}
async with MCPServerStreamableHttp(name="Context7", params=params) as server: ...
```
> ⚠️ Windows + Jupyter: `agents.mcp.server.stdio_client = functools.partial(agents.mcp.server.stdio_client, errlog=subprocess.DEVNULL)`.

## 2. Building your own server (Lab 2)
```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("accounts_server")

@mcp.tool()
async def get_balance(name: str) -> float:
    """Get the cash balance of the given account name."""
    return Account.get(name).balance

@mcp.resource("accounts://accounts_server/{name}")
async def read_account_resource(name: str) -> str:
    return Account.get(name.lower()).report()

if __name__ == "__main__":
    mcp.run(transport='stdio')
```
Use it: `{"command": "uv", "args": ["run", "-m", "backend.accounts_server"]}` → `MCPServerStdio` → `Agent(mcp_servers=[...])`. Low-level: `session.read_resource(uri)`.

## 3. Context engineering (Lab 3)
![Context engineering](../assets/gifs/12_context_engineering.png)

| Source | Server |
|---|---|
| Long-term memory (knowledge graph) | `npx -y @modelcontextprotocol/server-memory` |
| Web search | `npx -y tavily-mcp@latest` (`TAVILY_API_KEY`) |
| Agentic RAG | `uvx mcp-server-qdrant` |
| Market data | Massive's MCP server or `backend.market_server` |

```python
search_only = create_static_tool_filter(allowed_tool_names=["tavily_search"])
MCPServerStdio(params=tavily_params, client_session_timeout_seconds=60, tool_filter=search_only)
```

## 4. Capstone: Autonomous Traders (Labs 4–5)
![Traders](../assets/gifs/13_traders.gif)

Warren, George, Ray and Cathie + a Researcher, on a timer. **Not for real trading decisions.**
- Researcher as a tool: `researcher.as_tool(tool_name="Researcher", tool_description=...)`.
```python
async with AsyncExitStack() as stack:
    trader_servers = [await stack.enter_async_context(s) for s in trader_mcp_servers()]
    researcher_servers = [await stack.enter_async_context(s) for s in researcher_mcp_servers(self.name)]
    await self.run_agent(trader_servers, researcher_servers)
```
- `trading_floor.py`: `asyncio.gather(*[trader.run() for trader in traders])` every `RUN_EVERY_N_MINUTES`.
- Lab 5: `add_trace_processor(LogTracer())`, `change_strategy` feedback, FastAPI + Vite frontend.

> 💸 The trading floor spends API credits every run — stop it when done.

## ✅ Syntax to remember
| Syntax | What it does |
|---|---|
| `MCPServerStdio(params={...}, client_session_timeout_seconds=60)` | local server |
| `MCPServerStreamableHttp(name=, params={"url":...})` | remote server |
| `await server.list_tools()` | see its tools |
| `Agent(..., mcp_servers=[s1, s2])` | give MCP tools to an agent |
| `create_static_tool_filter(allowed_tool_names=[...])` | expose only some tools |
| `FastMCP("name")`, `@mcp.tool()`, `@mcp.resource(...)`, `mcp.run(transport='stdio')` | build a server |
| `AsyncExitStack` + `enter_async_context` | many servers at once |

> 🧠 **Memory trick (mine):** servers offer T-R-P: Tools, Resources, Prompts. stdio = same machine, HTTP = over the web.
