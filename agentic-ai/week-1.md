# Week 1 · Foundations — LLM APIs, tools and the hand-built agent loop

> 📂 **Repo files:** `1_foundations/1_lab1.ipynb` → `5_extra.ipynb`, plus `1_foundations/twin/` (`app.py`, `context.py`, `tools.py`). Guides: `guides/09_ai_apis_and_ollama.ipynb`, `guides/11_async_python.ipynb`.

🎬 Video: [`agentic_w1.mp4`](../assets/videos/agentic_w1.mp4)

![The agent loop](../assets/gifs/01_agent_loop.gif)

## Words decoded (plain English first)
| Term | Plain English meaning | In this course |
|---|---|---|
| **Agent** | someone who acts for you (like a travel agent) | an LLM that runs in a loop and uses tools to reach a goal |
| **Prompt** | a cue or hint (an actor's "prompt") | the text you send to the model |
| **System prompt** | the house rules before the game starts | the `"role": "system"` message |
| **Stateless** | no memory, like a calculator after you press C | each API call starts fresh |
| **Tool** | something that extends what you can do | a Python function the LLM can *ask* you to run |
| **Endpoint** | the door at the end of the road | a URL you send requests to |
| **Environment variable** | a setting in the program's environment | keys in `.env`, loaded with `load_dotenv()` |

## 1. Calling an LLM (Lab 1)
```python
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)
openai = OpenAI()

messages = [{"role": "user", "content": "Tell me a fun fact"}]
response = openai.chat.completions.create(model="gpt-5.4-nano", messages=messages)
print(response.choices[0].message.content)
```
- `load_dotenv(override=True)` returns `False` usually because `.env` wasn't saved or isn't named exactly `.env` in the project root.
- Path to the answer: **choices → [0] → message → content**.
- Lab 1 chains calls: one LLM writes a hard question, a second answers, a third (`gpt-5.4`) judges.

## 2. Many models through one client (Lab 2)
```python
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
OLLAMA_BASE_URL = "http://localhost:11434/v1"

gemini = OpenAI(api_key=google_api_key, base_url=GEMINI_BASE_URL)
ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
response = gemini.chat.completions.create(model="gemini-3.1-flash-lite", messages=messages)
```
Also Anthropic, Groq, Grok (xAI), OpenRouter. On Ollama: pick small models (≈3 GB or less, e.g. `llama3.2`), not `:cloud` ones.

**LLM-as-a-judge:** one question to many models, a judge ranks them replying only with JSON `{"results": [...]}`, then `json.loads(results)` — the parallelization + evaluator idea.

## 3. Workflow patterns vs agents
![Workflow patterns](../assets/gifs/03_patterns.png)

From Anthropic's essay *Building Effective Agents*. **Workflow:** your code fixes the path. **Agent:** the LLM chooses its steps in a loop.

## 4. The illusion of memory (Lab 3)
![Memory illusion](../assets/gifs/02_memory_illusion.gif)
```python
def chat(message, history):
    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model="gpt-5.4-mini", messages=messages)
    return response.choices[0].message.content

gr.ChatInterface(chat).launch(inbrowser=True)
```
> ⚠️ With non-OpenAI models, clean history first: `history = [{"role": h["role"], "content": h["content"]} for h in history]`

## 5. Tools: the LLM asks, YOUR code runs
```python
def record_user_details(email, name="Name not provided", notes="not provided"):
    push(f"Recording interest from {name} with email {email} and notes {notes}")
    return "OK"

record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name":  {"type": "string", "description": "The user's name, if they provided it"},
            "notes": {"type": "string", "description": "Any additional info about the conversation that's worth recording to give context"}
        },
        "required": ["email"],
        "additionalProperties": False
    }
}
tools = [{"type": "function", "function": record_user_details_json}]
```

## 6. The agent loop, by hand (Labs 3–4)
```python
def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool = globals().get(tool_name)
        result = tool(**arguments) if tool else "No tool found"
        results.append({"role": "tool", "content": json.dumps(result), "tool_call_id": tool_call.id})
    return results

def chat(message, history):
    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model="gpt-5.4-mini", messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        results = handle_tool_calls(message.tool_calls)
        messages.append(message)
        messages.extend(results)
        response = openai.chat.completions.create(model="gpt-5.4-mini", messages=messages, tools=tools)
    return response.choices[0].message.content
```
- `finish_reason == "tool_calls"` → the model wants tools; it never runs code itself.
- Tool results need `"role": "tool"` and the matching `"tool_call_id"`.
- `if` → `while` turns a chatbot into an agent loop.
- `globals()` replaces a big IF; Ed notes deployment should be more protected — a plain dict of allowed tools is safer.

## 7. Project 1 — the Digital Twin (Lab 4)
- Built from your LinkedIn PDF (`pypdf.PdfReader`) and `summary.txt`.
- Tools: `record_user_details`, `record_unknown_question` → Pushover notifications.
- System prompt rules: professional, in character, "Never make up an answer".
- Modules: `context.py`, `tools.py`, `app.py`; run `uv run app.py` in `1_foundations/twin`.
- HuggingFace Spaces stopped free Gradio hosting on 9 July 2026; the course gives a Render alternative (`RENDER_INSTRUCTIONS.md`).

## 8. A more visible loop (5_extra)
Tools `create_checklist` and `mark_complete` + `rich` output: the model plans a checklist, then works through it.

## ✅ Syntax to remember
| Syntax | What it does |
|---|---|
| `load_dotenv(override=True)` | loads `.env` keys |
| `OpenAI(base_url=..., api_key=...)` | any OpenAI-compatible provider |
| `client.chat.completions.create(model=, messages=, tools=)` | one LLM call |
| `response.choices[0].finish_reason` | `"stop"` or `"tool_calls"` |
| `message.tool_calls[i].function.name / .arguments / .id` | tool, JSON args, id |
| `{"role": "tool", "content": ..., "tool_call_id": id}` | tool result |
| `gr.ChatInterface(fn).launch()` | chat UI |

> 🧠 **Memory trick (mine):** ASK → RUN → TELL → REPEAT.
