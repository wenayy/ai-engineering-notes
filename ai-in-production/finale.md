# Finale · Amazon Bedrock AgentCore + Strands Agents

> 📂 **Repo:** `ed-donner/production` → `finale/README.md` (uv project with `bedrock-agentcore`, `strands-agents`, `bedrock-agentcore-starter-toolkit`, `pydantic`).
> 🎬 Video: [`prod_finale.mp4`](../assets/videos/prod_finale.mp4)

![AgentCore](../assets/gifs/p09_agentcore.gif)

## Words decoded
| Term | Plain English meaning | In this course |
|---|---|---|
| **AgentCore** | the "core" (centre) services an agent needs | AWS runtime + tools + observability for agents |
| **Strands** | the threads of a rope | AWS's open-source agent framework (`from strands import Agent, tool`) |
| **Entrypoint** | the front door | the one function AgentCore calls with the payload |
| **Code Interpreter** | an interpreter translates; this one runs code | a sandbox that executes Python for the agent |
| **Streaming** | a tap that keeps flowing | `agent.stream_async()` + `yield` |

## Step 1 · IAM ("groan")
As root: group **`AgentAccess`** → `AmazonBedrockFullAccess`, `AWSCodeBuildAdminAccess`, `BedrockAgentCoreFullAccess` → add `aiengineer`. At the time of writing you also needed Claude Sonnet 4 access in **us-west-2**. Then as the IAM user: AgentCore → **Observability** → turn it on (free-tier option).

## Step 2 · The smallest agent
```python
from bedrock_agentcore import BedrockAgentCoreApp
from strands import Agent, tool
import math

app = BedrockAgentCoreApp()

@tool
def take_square_root(input_number: float):
    """Calculate the square root of the given number"""
    return str(math.sqrt(input_number))

agent = Agent(tools=[take_square_root])

@app.entrypoint
def invoke(payload):
    """Make a simple call to a Strands Agent"""
    result = agent(payload.get("prompt"))
    return result.message

if __name__ == "__main__":
    app.run()
```
```bash
uv run first.py      # local server on :8080
curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -d '{"prompt": "Hello can you hear me??"}'
```

## Step 3 · Deploy in three commands
```bash
uv run agentcore configure -e first.py          # add --region us-west-2 if your model lives there (student Andy C.'s tip)
uv run agentcore launch
uv run agentcore invoke '{"prompt": "Hello can you hear me??"}'
```
What `launch` did for you: built a container (CodeBuild), pushed it to ECR, created the IAM role, deployed a runtime, and you invoked it — **"a Week, in a Minute!!"**

## Step 4 · The looper (plan → act → check)
- Delete `first.py` first: only **one** module may have an entrypoint.
- `looper.py`: Pydantic `ToDoItem(description, completed)` + tools `create_todos(descriptions)`, `mark_complete(index)`, `list_todos()`; system prompt: plan with the todo tools, then carry out each step.
- Streaming entrypoint:
```python
@app.entrypoint
async def invoke(payload):
    stream = agent.stream_async(payload.get("prompt"))
    async for event in stream:
        if "data" in event:
            yield event["data"]
        elif "message" in event:
            yield "\n" + get_todo_report()
```
- Add the **Code Interpreter**:
```python
from bedrock_agentcore.tools.code_interpreter_client import CodeInterpreter
code_client = CodeInterpreter("us-west-2")

@tool
def execute_python(code: str) -> str:
    """Execute Python code in the code interpreter."""
    response = code_client.invoke("executeCode", {"language": "python", "code": code})
    ...
```
  New prompt rule: solve without Python first, then add a todo "Write Python code to…" and validate.
- Test question: a train leaves Boston at 2 pm at 60 mph, another leaves New York at 3 pm at 80 mph toward Boston — when do they meet?

## Step 5 · Observability
AgentCore console → Observability → agents, sessions, traces (you can even see throttling retries).

**Assignment:** add a Next.js frontend, the browser tool, and turn it into a personal Sidekick.

## ✅ Recall check
1. Which three policies does `AgentAccess` need, and why CodeBuild?
2. What are the three CLI commands, in order?
3. Why delete `first.py` before `looper.py`?
4. How does the looper check its own answer?

<details><summary>Answers</summary>

1. Bedrock, CodeBuild admin, AgentCore full access; CodeBuild builds the container during launch. 2. configure → launch → invoke. 3. Only one module with an entrypoint per project. 4. It writes and runs Python in the Code Interpreter.
</details>
