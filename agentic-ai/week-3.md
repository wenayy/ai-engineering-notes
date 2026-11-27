# Week 3 · CrewAI — agents, tasks, crews (YAML + crew.py)

> 📂 **Repo files:** `3_crewai/README.md` and `3_crewai/reference/`: `debate`, `financial_researcher`, `stock_picker`, `coder`, `engineering_team`, `researcher`. Make your own copies in `3_crewai/coursework/`. Docs: docs.crewai.com

🎬 Video: [`agentic_w3.mp4`](../assets/videos/agentic_w3.mp4)

![CrewAI](../assets/gifs/06_crewai.gif)

## Words decoded
| Term | Plain English | In CrewAI |
|---|---|---|
| **Crew** | a film crew: everyone has a job | a team of agents working through tasks |
| **Role / Goal / Backstory** | an actor's character sheet | the three fields of an agent's prompt |
| **Task** | a job on a to-do list | `description` + `expected_output`, given to one agent |
| **Sequential** | one after another | tasks run in order |
| **Hierarchical** | a ladder of bosses | a manager agent delegates |
| **Kickoff** | the first kick of a match | `crew().kickoff(inputs={...})` |
| **Context** | surrounding information | `context: [research_task]` passes one task's output on |

## 1. Setup and project shape
```bash
uv tool install crewai==1.14.4      # Ed pins this version
cd 3_crewai
crewai create crew my_project
cd my_project && crewai run
```
```
my_project/src/my_project/
  config/agents.yaml   <- WHO
  config/tasks.yaml    <- WHAT
  crew.py              <- HOW they are wired
  main.py              <- kickoff(inputs=...)
  tools/
```

## 2. agents.yaml and tasks.yaml (Financial Researcher)
```yaml
researcher:
  role: >
    Senior Financial Researcher for {company}
  goal: >
    Research latest company information, news and potential for {company}.
    To be successful, the research must be insightful, high quality, and up to date as of {current_date}.
  backstory: >
    You're a seasoned financial researcher with a talent for finding
    the most relevant information about {company}.
  llm: openai/gpt-5.4-mini
```
```yaml
analysis_task:
  description: >
    Analyze the research findings and create a comprehensive report on {company}.
  expected_output: >
    A polished, professional report on {company} ...
  agent: analyst
  context:
    - research_task
  output_file: output/report.md
```
Placeholders like `{company}` are filled from `kickoff(inputs=...)`; `>` folds lines into one string.

## 3. crew.py — the decorators
```python
@CrewBase
class FinancialResearcher():
    @agent
    def researcher(self) -> Agent:
        return Agent(config=self.agents_config['researcher'], verbose=True, tools=[SerperDevTool()])

    @agent
    def analyst(self) -> Agent:
        return Agent(config=self.agents_config['analyst'], verbose=True)

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config['research_task'])

    @task
    def analysis_task(self) -> Task:
        return Task(config=self.tasks_config['analysis_task'], output_file='output/report.md')

    @crew
    def crew(self) -> Crew:
        return Crew(agents=self.agents, tasks=self.tasks, process=Process.sequential, verbose=True, tracing=True)
```
The method name must match the YAML key. `SerperDevTool` needs `SERPER_API_KEY`.

## 4. The reference crews
| Crew | What it does | New idea |
|---|---|---|
| `debate` | one `debater` proposes and opposes a `{motion}`; a `judge` decides | one agent, several tasks; `output_file` per task |
| `financial_researcher` | researcher (Serper) → analyst → `report.md` | tools + `context` |
| `stock_picker` | trending companies → research → pick one + push notification | structured output, custom tool, hierarchical, memory |
| `coder` | writes and runs Python | sandbox tools in Docker |
| `engineering_team` | lead designs → backend, frontend (Gradio), test engineers | multi-agent team, MCP (Context7) |

```python
class TrendingCompany(BaseModel):
    """ A company that is in the news and attracting attention """
    name: str = Field(description="Company name")
    ticker: str = Field(description="Stock ticker symbol")
    reason: str = Field(description="Reason this company is trending in the news")

@crew
def crew(self) -> Crew:
    manager = Agent(config=self.agents_config['manager'], allow_delegation=True)
    return Crew(agents=self.agents, tasks=self.tasks, process=Process.hierarchical,
                verbose=True, memory=True, tracing=True, manager_agent=manager)
```
```python
from crewai.tools import tool

@tool("Send Push Notification")
def send_push_notification(message: str) -> str:
    """Use this tool to send a push notification to the user."""
    ...
```
- `sandbox_tools.py`: `run_sandbox_python` runs code in an ephemeral Docker container — **Docker Desktop must be running**.
- MCP in CrewAI: `Agent(config=..., mcps=["https://mcp.context7.com/mcp"])`.

## ✅ Syntax to remember
| Syntax | What it does |
|---|---|
| `crewai create crew NAME` / `crewai run` | scaffold / run |
| `role`, `goal`, `backstory`, `llm` | agent (agents.yaml) |
| `description`, `expected_output`, `agent`, `context`, `output_file` | task (tasks.yaml) |
| `@CrewBase`, `@agent`, `@task`, `@crew` | auto-collect agents/tasks |
| `Task(config=..., output_pydantic=Model)` | structured output |
| `Process.sequential` / `Process.hierarchical` + `manager_agent=` | order vs delegation |
| `@tool("Name")` | custom tool |
| `Crew().crew().kickoff(inputs={...})` | start it |

> 🧠 **Memory trick (mine):** an agent is R-G-B (Role, Goal, Backstory); a task is D-E-A (Description, Expected output, Agent).
