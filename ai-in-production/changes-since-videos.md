# 🔄 Changes since the videos (read before you follow a lecture)

The course repos were updated after recording. When a video and the repo disagree, **the repo wins**. Sources: `production/AGENTS.md`, the week guides, and the current Terraform/code.

| Area | In the videos | Now | Where |
|---|---|---|---|
| Week 1 hosting | AWS App Runner | **Lambda container + Lambda Web Adapter + Function URL** (App Runner closed to new customers 30 Apr 2026). ECS Express Mode rejected: ALB ≈ $16–20/month idle, no scale-to-zero | `week1/day5.md` |
| AWS account | simple sign-up | **advanced sign-up + Paid plan** (free-plan / simplified accounts can't make IAM users & groups the course way) | `week1/day5.md` |
| IAM group | `AWSAppRunnerFullAccess` | **`AWSLambda_FullAccess`** | `week1/day5.md` |
| Clerk | `<SignedIn>`, `<SignedOut>`, `<Protect>` | **Clerk v7 `<Show when=…>`**; `afterSignOutUrl` removed | `AGENTS.md`, `week1/day3.md` |
| Clerk tokens | — | JWT **expires after 60 s** → reconnect with fresh token on 403 | `community_contributions/jwt_token_60s_fix.md` |
| Env var name | — | must be `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (Vercel integration may create the wrong name) | `week1/day3.md` |
| Bedrock access | request model access; `amazon.nova-lite-v1:0` | **quotas, no access request**; `global.amazon.nova-2-lite-v1:0` (fallback `us.`/`eu.`/`ap.`) | `week2/day3.md` |
| CloudFront | — | choose **Pay as you go**, not the free plan ("It's a trap!!") | `week2/day2.md` |
| GitHub OIDC | `repo:owner/repo:*` | also `repo:owner@*/repo@*:*` for repos created after **15 Jul 2026** | `week2/day5.md` |
| Alex researcher | App Runner + hard-coded region/model in `server.py` | **Lambda container + public Function URL**, region/model from Terraform variables (`bedrock_region`, `researcher_model`) | `alex/guides/4_researcher.md`, `terraform/4_researcher` |
| Alex retirement agent | tools to save to DB | **no tools**; handler saves the result | `backend/retirement` |
| Cyber GCP | Container Registry (gcr.io) | Terraform uses **Artifact Registry** | `cyber/terraform/gcp/main.tf` |
| Cyber MCP | — | MCP pinned to **1.12.2** | `cyber/CLAUDE.md` |
| Terraform install | `brew install terraform` | `brew tap hashicorp/tap && brew install hashicorp/tap/terraform` (licensing change) | `week2/day4.md` |
