# AI Engineering Notes

Study notes for two of **Ed Donner's** courses, written to understand how things really work and to remember what matters when building them:

- **Agentic AI Engineering** ([ed-donner/agents](https://github.com/ed-donner/agents)): the agent loop, frameworks and MCP.
- **AI in Production** ([ed-donner/production](https://github.com/ed-donner/production), [cyber](https://github.com/ed-donner/cyber), [alex](https://github.com/ed-donner/alex)): shipping AI apps with Docker, AWS Lambda, IAM, Terraform, CI/CD, Azure, GCP and a multi-agent system.

## Start here
👉 **[Course notes: Agentic AI Engineering](agentic-ai/README.md)**

👉 **[Course notes: AI in Production](ai-in-production/README.md)** — with deep dives on [IAM](ai-in-production/iam-deep-dive.md) and [Terraform](ai-in-production/terraform-deep-dive.md)

| Week | Topic | Notes | Explainer video |
|---|---|---|---|
| 1 | Foundations: tools and the agent loop | [week-1](agentic-ai/week-1.md) | [agentic_w1.mp4](assets/videos/agentic_w1.mp4) |
| 2 | OpenAI Agents SDK | [week-2](agentic-ai/week-2.md) | [agentic_w2.mp4](assets/videos/agentic_w2.mp4) |
| 3 | CrewAI | [week-3](agentic-ai/week-3.md) | [agentic_w3.mp4](assets/videos/agentic_w3.mp4) |
| 4 | LangChain and LangGraph | [week-4](agentic-ai/week-4.md) | [agentic_w4.mp4](assets/videos/agentic_w4.mp4) |
| 5 | Agent frameworks (ADK, Strands, Pydantic AI, MAF, Agno, Mastra) | [week-5](agentic-ai/week-5.md) | [agentic_w5.mp4](assets/videos/agentic_w5.mp4) |
| 6 | MCP | [week-6](agentic-ai/week-6.md) | [agentic_w6.mp4](assets/videos/agentic_w6.mp4) |

Also: [syntax cheat-sheet](agentic-ai/cheat-sheet.md) · [build your own agent](agentic-ai/build-your-own.md)

### AI in Production

| Part | Topic | Notes | Explainer video |
|---|---|---|---|
| Week 1 | SaaS on Vercel, Clerk auth, one container on AWS Lambda | [week-1](ai-in-production/week-1.md) | [prod_w1.mp4](assets/videos/prod_w1.mp4) |
| Deep dive | AWS IAM | [iam-deep-dive](ai-in-production/iam-deep-dive.md) | [prod_iam.mp4](assets/videos/prod_iam.mp4) |
| Week 2 | Digital Twin: serverless AWS, Bedrock, Terraform, GitHub Actions + OIDC | [week-2](ai-in-production/week-2.md) | [prod_w2.mp4](assets/videos/prod_w2.mp4) |
| Deep dive | Terraform | [terraform-deep-dive](ai-in-production/terraform-deep-dive.md) | [prod_terraform.mp4](assets/videos/prod_terraform.mp4) |
| Week 3 | Azure + GCP; Alex: SageMaker, S3 Vectors, Researcher | [week-3](ai-in-production/week-3.md) | [prod_w3.mp4](assets/videos/prod_w3.mp4) |
| Week 4 | Alex: Aurora, agent orchestra with SQS, frontend, enterprise grade | [week-4](ai-in-production/week-4.md) | [prod_w4.mp4](assets/videos/prod_w4.mp4) |
| Finale | Bedrock AgentCore + Strands | [finale](ai-in-production/finale.md) | [prod_finale.mp4](assets/videos/prod_finale.mp4) |

Also: [Linux & command line](ai-in-production/linux.md) · [changes since the videos](ai-in-production/changes-since-videos.md) · [dictionary](ai-in-production/dictionary.md) · [command cheat sheet](ai-in-production/cheat-sheet.md) · [interview questions](ai-in-production/interview-questions.md)

![The agent loop](assets/gifs/01_agent_loop.gif)

## What's inside
- **Week-by-week notes**: plain-English definitions, the key code from each lab, common mistakes, and a "syntax to remember" table.
- **Animated diagrams** (`assets/gifs/`, `assets/svg/`) and **narrated explainer videos** (`assets/videos/`), one per week, each built around a single everyday analogy.
- **Tooling** (`tools/`) used to generate the diagrams and videos.

## Conventions
- Facts, code and numbers come from the course repository.
- Anything added from outside the course is marked *(general knowledge)*; memory tricks are marked as my own.
- The notes are a personal study aid, not official course material. All course content belongs to its author.
