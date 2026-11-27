# 🛠️ Build your own agent — a playbook from the course's lessons

> The **lessons** come from the course (source given). The **build order** and **project ideas** are my suggestions.

## Lessons from the course
| Lesson | Where |
|---|---|
| Type an agent loop from scratch once | Week 1, `5_extra` |
| Frameworks are abstraction layers over the same `if`/`while` tool code | Week 1, Lab 3 |
| Orchestration by code = predictable; by LLM = powerful. Deep Research uses code + structured outputs | Week 2, Labs 2 & 4 |
| Prefer agents-as-tools over handoffs | Week 2, Lab 2 |
| A simple explicit check often beats framework guardrail "voodoo" | Week 2, Lab 3 |
| Pick the lowest layer that does the job | Week 4, Labs 4 & 5 |
| Evaluator with success criteria, call limit, human approval | Week 4, Sidekick |
| The agent owns decisions; tools own mechanics | Week 5, Day 5 |
| Design around managing context, not job titles | Week 6, Lab 4 |
| Restricting tools is context engineering | Week 6, Labs 3 & 4 |
| Let results feed back into instructions (`change_strategy`) | Week 6, Lab 5 |
| Watch API usage; loops spend money | Weeks 2, 6 |

## Suggested build order (mine)
1. One-sentence problem + success criteria.
2. Raw loop with 1–2 tools; print every tool call.
3. Move to the OpenAI Agents SDK; check the trace.
4. Structured output where code reads the answer.
5. An evaluator agent returning `{passed, feedback}`; retry up to N times.
6. Memory (`SQLiteSession`) only if needed.
7. Swap a tool for an MCP server, or wrap yours with FastMCP.
8. Add `gr.ChatInterface` and deploy.
9. Rebuild in a second framework.

## Practice ideas (mine)
- Interview-prep researcher (Deep Research pattern).
- Fintech news watcher crew with push summaries (educational only).
- Notes → quiz agent via the filesystem MCP server, with an evaluator.
- Your digital twin, deployed.

## Done checklist
- [ ] Clear tool descriptions + typed args
- [ ] Max-turns / call limit
- [ ] Risky actions need approval or a sandbox
- [ ] Structured outputs where code depends on them
- [ ] A trace you can inspect
- [ ] Secrets in `.env`, never in git
