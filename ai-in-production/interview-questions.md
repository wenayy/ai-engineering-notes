# 🎤 Production interview questions (answer from the course)

> Answer out loud in 60 seconds, then open the hint. Questions are mine; the answers use only what the course builds.

## IAM & security
1. **Explain identity-based vs resource-based policies with a course example.**
<details><summary>Hint</summary>Identity: Lambda execution role allows `bedrock:InvokeModel`. Resource: `aws_lambda_permission` lets API Gateway invoke the function; S3 bucket policy; ECR repo policy for Lambda.</details>

2. **How does GitHub Actions deploy to AWS without storing access keys?**
<details><summary>Hint</summary>OIDC provider in IAM; role trust: Federated GitHub, `sts:AssumeRoleWithWebIdentity`, `aud = sts.amazonaws.com`, `sub` like `repo:owner/repo:*`; workflow `id-token: write` + `configure-aws-credentials` → short-lived credentials.</details>

3. **Your Lambda gets AccessDenied on S3 but you are an admin. Why?**
<details><summary>Hint</summary>The function uses its execution role, not your user.</details>

4. **How is the API protected if the Function URL / API Gateway has no auth?**
<details><summary>Hint</summary>Clerk JWT in `Authorization: Bearer`, verified in FastAPI with JWKS public keys (`ClerkHTTPBearer`). Watch the 60-second token expiry.</details>

5. **Name three enterprise security add-ons from guide 8 and what each stops.**
<details><summary>Hint</summary>WAF (rate-based + SQL injection rules), VPC endpoints (traffic stays inside AWS), GuardDuty (threat detection from logs).</details>

## Terraform
6. **What is Terraform state and what happens if you lose it?**
<details><summary>Hint</summary>Map of code names → real IDs. Lost → Terraform tries to recreate → "already exists" → `terraform import`.</details>

7. **Why remote state with locking for CI?**
<details><summary>Hint</summary>Laptop and GitHub Actions share one state in S3; DynamoDB lock stops two applies at once; versioning allows recovery.</details>

8. **Workspaces vs separate folders — when did the course use each?**
<details><summary>Hint</summary>Twin: one config, workspaces dev/test/prod. Alex: one folder per part, independent local state, deploy/destroy step by step.</details>

9. **Terraform says "No changes" but you changed your Docker code.**
<details><summary>Hint</summary>Docker provider doesn't see code changes → `taint` or a new image tag (Alex uses `deploy-<timestamp>`).</details>

## Serverless architecture
10. **Why did the course move from App Runner to Lambda, and what makes a web app run on Lambda?**
<details><summary>Hint</summary>App Runner closed to new customers (30 Apr 2026). Lambda Web Adapter (event ↔ HTTP), Function URL, RESPONSE_STREAM, reserved concurrency.</details>

11. **Walk me through a request in the Twin architecture.**
<details><summary>Hint</summary>Browser → CloudFront → S3 (pages). Browser → API Gateway → Lambda (Mangum + FastAPI) → Bedrock; memory JSON in S3.</details>

12. **Why serve the API under the same CloudFront domain in Alex?**
<details><summary>Hint</summary>`/api/*` behavior → API Gateway (no caching, forwards Authorization); one domain simplifies CORS; 403/404 → index.html for SPA routing.</details>

13. **Why use SQS between the API and the agents? Explain the visibility timeout choice.**
<details><summary>Hint</summary>Analysis takes 90–120 s; API returns at once. 910 s > 900 s Planner timeout so a job isn't processed twice; 3 receives → DLQ.</details>

14. **Why Aurora Serverless v2 with the Data API?**
<details><summary>Hint</summary>Relational data with joins, JSONB, HTTP access from Lambda without VPC/connection pools; scales 0.5–1 ACU; cost ~$43/month at minimum.</details>

## AI in production
15. **Why five agents instead of one?**
<details><summary>Hint</summary>Specialization, reliability (small prompts), parallelism, maintainability, cost.</details>

16. **What's the "tools vs structured outputs" limitation and how did Alex design around it?**
<details><summary>Hint</summary>LiteLLM + Bedrock: not both on one agent. Tagger = structured output; Reporter/Planner = tools; Charter = JSON text parsed in code.</details>

17. **SageMaker vs Bedrock?**
<details><summary>Hint</summary>SageMaker: host your chosen/fine-tuned model (MiniLM embeddings), pay infra, MLOps. Bedrock: foundation models via API, pay per token.</details>

18. **What are guardrails in practice?**
<details><summary>Hint</summary>Plain validation code: check Charter JSON with a safe fallback, filter prompt-injection phrases, cap response size, retry with backoff.</details>

19. **How do you observe agents in Lambda?**
<details><summary>Hint</summary>LangFuse via Logfire instrumentation; `with observe():` flushes before the Lambda freezes; CloudWatch dashboards, structured logs, alarms.</details>

20. **How do you keep a learning AWS account cheap?**
<details><summary>Hint</summary>Budgets + MFA, reserved concurrency, no provisioned concurrency, CloudFront pay-as-you-go, destroy Aurora, scheduler off, `terraform destroy`, Resource Explorer for leftovers.</details>
