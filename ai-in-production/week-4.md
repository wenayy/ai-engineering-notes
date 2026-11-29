# Week 4 · Alex part 2: Aurora → agent orchestra → frontend → enterprise grade

> 📂 **Repo:** `ed-donner/alex` → `guides/5_database.md` … `8_enterprise.md`, `backend/{planner,tagger,reporter,charter,retirement,api,database}`, `terraform/5_database` … `8_enterprise`.
> 🎬 Video: [`prod_w4.mp4`](../assets/videos/prod_w4.mp4)

![Agent orchestra](../assets/gifs/p08_alex_agents.gif)

## Words decoded
| Term | Plain English meaning | In this course |
|---|---|---|
| **Aurora Serverless v2** | Aurora = dawn; a cloud PostgreSQL that grows/shrinks | Alex's database |
| **ACU** | Aurora Capacity Unit: a "size" of database brain | min 0.5, max 1 (~$43/month at 0.5) |
| **Data API** | SQL sent over HTTPS | Lambdas need no VPC or connection pool |
| **JSONB** | JSON stored in binary, queryable | one column per agent's result |
| **Orchestrator** | the conductor of an orchestra | the Planner agent |
| **Queue** (SQS) | a waiting line / post box | `alex-analysis-jobs` |
| **Visibility timeout** | "I'm holding this letter, others can't see it" | 910 s |
| **Dead Letter Queue** | the post office's "undeliverable" box | `alex-analysis-jobs-dlq` |
| **Monte Carlo** | named after the casino: many random dice rolls | 500 random market futures for retirement |
| **Guardrail** | the rail at the road's edge | validation code before/after an agent |
| **Observability** | "able to be observed" from outside | LangFuse traces, CloudWatch dashboards |

## Day 1 · Guide 5: Aurora Serverless v2 + Data API
**Why Aurora (guide's table):** DynamoDB has no joins; normal RDS needs VPC networking and runs always; DocumentDB/Neptune/Timestream are the wrong shape. Aurora PostgreSQL + Data API = full SQL, JSONB, HTTP access from Lambda.

1. IAM: custom `AlexRDSCustomPolicy` + managed `AmazonRDSDataFullAccess`, `AWSLambda_FullAccess`, `AmazonSQSFullAccess`, `AmazonEventBridgeFullAccess`, `SecretsManagerReadWrite` → `AlexAccess`.
2. `terraform/5_database` (`min_capacity = 0.5`, `max_capacity = 1.0`), 10–15 min:
```hcl
resource "aws_rds_cluster" "aurora" {
  engine               = "aurora-postgresql"
  engine_mode          = "provisioned"        # Serverless v2 uses provisioned mode + db.serverless instances
  engine_version       = "15.12"
  serverlessv2_scaling_configuration {
    min_capacity = var.min_capacity
    max_capacity = var.max_capacity
  }
  enable_http_endpoint = true                 # ← the Data API
  skip_final_snapshot  = true                 # dev only
}
resource "aws_rds_cluster_instance" "aurora" { instance_class = "db.serverless" }
```
   Password: `random_password` (32 chars) → **Secrets Manager** `alex-aurora-credentials-<hex>` (`recovery_window_in_days = 0` for dev). Network: default VPC subnets, security group port 5432 from inside the VPC.
3. `.env`: `AURORA_CLUSTER_ARN`, `AURORA_SECRET_ARN`.
4. `backend/database`: `uv run test_data_api.py` → `run_migrations.py` → `seed_data.py` (22 ETFs) → `reset_db.py --with-test-data` → `verify_database.py`.

**Schema (5 tables)**
| Table | Key columns |
|---|---|
| `users` | `clerk_user_id` PK, `years_until_retirement`, `target_retirement_income`, `asset_class_targets` / `region_targets` (JSONB) |
| `accounts` | `id` uuid, `clerk_user_id`, `account_name`, `cash_balance` |
| `positions` | `account_id`, `symbol` → instruments, `quantity`, `as_of_date` |
| `instruments` | `symbol` PK, `current_price`, `allocation_regions/sectors/asset_class` (JSONB, each sums to 100) — shared |
| `jobs` | `status`, `request_payload`, **`report_payload`** (Reporter), **`charts_payload`** (Charter), **`retirement_payload`** (Retirement), **`summary_payload`** (Planner), `error_message` |

Each agent writes **its own JSONB column** → no merging logic. Pydantic validates everything before insert.
💰 0.5 ACU ≈ $43/month → **destroy `5_database` when you stop for the day** (biggest saving).

## Day 2 · Guide 6: the agent orchestra ⭐ ("the big one")
| Agent | Job | Tools or structured output? |
|---|---|---|
| **Planner** | orchestrator | tools: `invoke_reporter`, `invoke_charter`, `invoke_retirement` (each = `lambda_client.invoke(..., InvocationType="RequestResponse")`) |
| **Tagger** | classify ETFs/stocks (asset class, region, sector) | **structured output** (`output_type=InstrumentClassification`, `tools=[]`) |
| **Reporter** | markdown portfolio report | tool `get_market_insights` (S3 Vectors via SageMaker) + context `Agent[ReporterContext]` |
| **Charter** | 4–6 Recharts charts | no tools; returns JSON, handler `json.loads` → `db.jobs.update_charts` |
| **Retirement** | projections | no tools now; Python Monte Carlo (500 runs: equities mean 7% sd 18%, bonds 4%/5%, real estate 6%/12%) + LLM explanation |

> ⚠️ **Rule from `gameplan.md`:** with LiteLLM + Bedrock, one agent uses **Tools OR Structured Outputs, never both**.

```python
# the standard shape of every agent's lambda_handler
model = LitellmModel(model=f"bedrock/{model_id}")       # needs os.environ["AWS_REGION_NAME"]
with trace("Reporter Agent"):
    agent = Agent[ReporterContext](name="Report Writer", instructions=REPORTER_INSTRUCTIONS, model=model, tools=tools)
    result = await Runner.run(agent, input=task, context=context, max_turns=10)

@function_tool
async def get_market_insights(wrapper: RunContextWrapper[ReporterContext], symbols: List[str]) -> str: ...
```
**Planner flow** (`planner/lambda_handler.py`): SQS record body = `job_id` → status `running` → tag instruments missing allocations (calls Tagger) → refresh prices from **Polygon.io** (free: 5 calls/min, end-of-day) → `Runner.run(planner, max_turns=20)` → status `completed` (on error: `failed` + message). Wrapped in **tenacity** `@retry(RateLimitError, stop_after_attempt(5), wait_exponential(min=4, max=60))`.

**Config:** `.env` `BEDROCK_MODEL_ID=us.amazon.nova-pro-v1:0`, `BEDROCK_REGION=us-west-2`, `POLYGON_API_KEY`, `POLYGON_PLAN=free`.

**Test → package → deploy → test**
```bash
cd backend/tagger && uv run test_simple.py        # local, MOCK_LAMBDAS=true; repeat for each agent
cd backend && uv run test_simple.py               # Passed: 5/5
uv run package_docker.py                          # Docker = Linux-compatible zips (52–72 MB each) — is Docker Desktop running?
cd ../terraform/6_agents && terraform apply       # 25 resources
cd ../../backend && uv run deploy_all_lambdas.py
uv run test_full.py                               # whole pipeline through SQS, 90–120 s
uv run test_scale.py ; uv run check_jobs.py
```

### The SQS settings ⭐ (understand these)
![SQS lifecycle](../assets/gifs/p06_sqs_lifecycle.gif)

| Setting (`6_agents/main.tf`) | Value | Why |
|---|---|---|
| `visibility_timeout_seconds` | **910** | Planner timeout 900 s + 10 s buffer → a job never runs twice |
| `receive_wait_time_seconds` | 10 | long polling (fewer empty receives) |
| `message_retention_seconds` | 86400 | keep 1 day |
| redrive `maxReceiveCount` | **3** | then → DLQ `alex-analysis-jobs-dlq` |
| event source mapping `batch_size` | 1 | one job per Planner run |
| Planner Lambda | 900 s, 2048 MB | coordinates everything |
| other agents | 300 s, 1024 MB | |
| Lambda zips | via S3 bucket `alex-lambda-packages-<acct>` | zips > 50 MB can't be uploaded directly |

One shared role `alex-lambda-agents-role`: logs, SQS receive/delete, `lambda:InvokeFunction` on `alex-*`, `rds-data` on the cluster, `secretsmanager:GetSecretValue` on the secret, S3 Vectors query, `sagemaker:InvokeEndpoint`, Bedrock on `*` regions. → [IAM deep dive §6](iam-deep-dive.md#6-least-privilege-in-the-alex-code-study-these)

## Day 3 · Guide 7: frontend + API
- Clerk again: `frontend/.env.local` (`NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`, redirects to `/dashboard`, `NEXT_PUBLIC_API_URL`), root `.env` `CLERK_JWKS_URL`.
- Local: `cd scripts && uv run run_local.py` → FastAPI :8000 (`/docs`) + Next.js :3000. Endpoints: `GET /api/user`, `GET /api/accounts`, `POST /api/positions`, **`POST /api/analyze`** (creates job, sends to SQS), `GET /api/jobs/{job_id}`.
- `terraform/7_frontend` (10–15 min): S3 website bucket, API Lambda (`backend/api/package_docker.py` → `api_lambda.zip`, FastAPI + **Mangum**), **HTTP API** routes `ANY /api/{proxy+}`, CloudFront.
- Auth is checked **inside FastAPI** (`ClerkHTTPBearer`), not by an API Gateway authorizer.
- Build & ship: `cd frontend && npm run build` → `cd scripts && uv run deploy.py` (upload + CloudFront invalidation).

**CloudFront with two origins (key idea)**
| Path | Origin | Caching |
|---|---|---|
| default `/*` | S3 website (HTTP only) | TTL 3600 / max 86400 |
| `/api/*` | API Gateway (HTTPS only) | TTL 0; forwards `Authorization`, `Content-Type`, `Accept`, query strings |
| errors 403/404 | → `/index.html` | lets the single-page app handle routes |

Same domain for site and API → simpler CORS. Expected cost with everything on: ~$50–70/month, mostly Aurora.

## Day 4 · Guide 8: enterprise grade (6 pillars)
**Mnemonic S-S-M-G-E-O (mine): "Six Smart Monitors Guard Every Output"** → Scalable · Secure · Monitored · Guarded · Explainable · Observable.

| Pillar | What the guide adds |
|---|---|
| **Scalable** | Lambda 1,000 concurrent by default; Aurora up to 128 ACU; API Gateway throttling; reserved concurrency; load test with `ab -n 1000 -c 50`; consider Step Functions for complex flows |
| **Secure** | least-privilege IAM, JWT on every request, throttling (DDoS + runaway cost), CORS, CSP header against XSS, Secrets Manager; optional (paid): **WAF** (rate limit 2000/IP + SQLi rule set), **VPC endpoints**, **GuardDuty** |
| **Monitored** | structured JSON logs (`PLANNER_STARTED`, `AGENT_INVOKED`, `PLANNER_COMPLETED` + duration); `terraform/8_enterprise` → 2 CloudWatch dashboards (Bedrock/SageMaker usage, agent performance); alarm: Lambda Errors > 5 in 5 min → SNS email; watch the DLQ |
| **Guarded** | validate Charter JSON (safe fallback `{"charts": []}`), reject prompt-injection phrases, truncate responses > 50,000 chars, retries with tenacity |
| **Explainable** | add a `rationale` field to the Tagger's Pydantic class **before** the classification fields (the model reasons first, not afterwards); Reporter: Recommendation / Reasoning / Impact / Priority; audit log with a SHA-256 of the input |
| **Observable** | **LangFuse**: keys in `6_agents/terraform.tfvars` (`langfuse_public_key`, `langfuse_secret_key`, `langfuse_host`, **`openai_api_key`** — needed for trace export even with Bedrock); `with observe():` sets up Logfire instrumentation and **flushes traces before Lambda freezes**; `uv run watch_agents.py` |

> Note: some code in guide 8 is illustrative (for example its `planner_policy` IAM snippet); the real `6_agents/main.tf` uses one shared role.

## ✅ Recall check
1. Why Aurora + Data API instead of DynamoDB or plain RDS?
2. Why does each agent write to its own JSONB column?
3. Visibility timeout is 910. What goes wrong if it's 300?
4. Which agents use tools and which use structured output?
5. Why put `rationale` *before* the classification fields?
6. Traces show success in logs but nothing in LangFuse. First suspect?
7. Biggest cost in Alex and how to stop it?

<details><summary>Answers</summary>

1. Portfolios are relational (joins); Data API avoids VPC/connection pools; RDS is always on and needs networking. 2. No merge conflicts or merge logic; agents run in parallel. 3. The message reappears while the Planner (up to 900 s) is still working → the job runs twice. 4. Tools: Planner, Reporter. Structured output: Tagger. Neither: Charter (raw JSON), Retirement (now). 5. So the model reasons before deciding, instead of justifying afterwards. 6. `OPENAI_API_KEY` missing on the Lambda. 7. Aurora (~$43/month at 0.5 ACU) → `terraform destroy` in `5_database`.
</details>
