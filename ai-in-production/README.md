# AI in Production (Ed Donner) — study notes

> Course repos: [`ed-donner/production`](https://github.com/ed-donner/production) (Weeks 1–2 + finale) · [`ed-donner/cyber`](https://github.com/ed-donner/cyber) (Week 3 Days 1–2) · [`ed-donner/alex`](https://github.com/ed-donner/alex) (Week 3 Day 3 → Week 4).
> Facts come from those repos. Anything from outside is marked *(general knowledge)*; memory tricks are marked *(mine)*.

## 🗺️ The course in one line per week
| Week | You build | The hard part | Notes | Video |
|---|---|---|---|---|
| 1 | MediNotes SaaS: Vercel → Clerk auth & billing → **one container on Lambda** | AWS account, IAM, Docker, Lambda settings | [week-1](week-1.md) | [▶](../assets/videos/prod_w1.mp4) |
| 2 | Digital Twin: S3 + CloudFront + API Gateway + Lambda + Bedrock → **Terraform** → **GitHub Actions + OIDC** | Terraform state, workspaces, remote state, OIDC | [week-2](week-2.md) | [▶](../assets/videos/prod_w2.mp4) |
| ⭐ | **IAM deep dive** | users/groups/policies/roles, execution vs resource policies, OIDC trust | [iam-deep-dive](iam-deep-dive.md) | [▶](../assets/videos/prod_iam.mp4) |
| ⭐ | **Terraform deep dive** | I-P-A-D, state, patterns, troubleshooting | [terraform-deep-dive](terraform-deep-dive.md) | [▶](../assets/videos/prod_terraform.mp4) |
| 3 | Cyber analyzer on **Azure + GCP**; Alex 1–4: SageMaker, S3 Vectors, Researcher | multi-cloud setup, embeddings pipeline | [week-3](week-3.md) | [▶](../assets/videos/prod_w3.mp4) |
| 4 | Alex 5–8: Aurora, **5-agent orchestra with SQS**, frontend, enterprise grade | SQS, Data API, tools vs structured outputs, guardrails, observability | [week-4](week-4.md) | [▶](../assets/videos/prod_w4.mp4) |
| 🎓 | Bedrock **AgentCore** + Strands | deploy an agent in 3 commands | [finale](finale.md) | [▶](../assets/videos/prod_finale.mp4) |

Extras: [🐧 Linux & command line](linux.md) · [📖 dictionary](dictionary.md) · [⚡ cheat sheet](cheat-sheet.md) · [🎤 interview questions](interview-questions.md) · [🔄 changes since the videos](changes-since-videos.md)

## 🧭 Learning path (order that makes it stick)
1. **Changes since the videos** (5 min) — so lectures don't confuse you.
2. Week 1 → **IAM deep dive** → Week 2 → **Terraform deep dive** (IAM and Terraform come back every week after this).
3. Week 3 → Week 4 → Finale.
4. Dictionary + interview questions as daily review.

## 🔁 Memory routine (spaced repetition)
| When | What (20–30 min) |
|---|---|
| Day 0 | Read one page fully. Watch its video. Answer its recall check out loud. |
| Day 1 | Recall check again **without reading**. Re-read only what you missed. |
| Day 3 | Draw the page's GIF diagram from memory on paper, then compare. |
| Day 7 | 5 interview questions + 10 dictionary words. |
| Day 14 / 30 | Explain the whole week to an imaginary junior in 3 minutes. |

## 🎯 Daily quest (pick one, 15 min)
- Draw the Week 1 request path: Browser → Function URL → Web Adapter → FastAPI → OpenAI.
- Write an IAM trust policy for Lambda from memory, then for GitHub OIDC.
- Say I-P-A-D and what each Terraform command reads and writes.
- Explain why the SQS visibility timeout is 910 seconds.
- List 5 things that cost money even when idle in this course and how to stop each.

## 🧠 Big mnemonics (mine)
- **Build → Push → Point** (Docker → ECR → Lambda)
- **U-G-P-R**: Users & Groups = people · Policies = rules · Roles = hats
- **E-A-R**: a policy statement = Effect, Action, Resource
- **I-P-A-D**: Init, Plan, Apply, Destroy
- **Passport, not keys**: OIDC
- **Queue → Plan → Delegate → Store**: Alex's agent flow
- **Six Smart Monitors Guard Every Output**: Scalable, Secure, Monitored, Guarded, Explainable, Observable

## Diagrams
| | |
|---|---|
| ![](../assets/gifs/p01_lambda_container.gif) | ![](../assets/gifs/p02_iam_model.gif) |
| ![](../assets/gifs/p03_twin_aws.gif) | ![](../assets/gifs/p04_terraform_flow.gif) |
| ![](../assets/gifs/p05_oidc_remote_state.gif) | ![](../assets/gifs/p06_sqs_lifecycle.gif) |
| ![](../assets/gifs/p07_alex_research.gif) | ![](../assets/gifs/p08_alex_agents.gif) |
| ![](../assets/gifs/p09_agentcore.gif) | ![](../assets/gifs/p10_multicloud.gif) |
