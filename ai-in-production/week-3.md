# Week 3 · Multi-cloud (Azure + GCP) → Alex part 1: SageMaker, S3 Vectors, Researcher

> 📂 **Repos:** Days 1–2 → `ed-donner/cyber` (`week3/day1.part0–2.md`, `day2.part1–2.md`, `terraform/azure`, `terraform/gcp`). Days 3–5 → `ed-donner/alex` (`guides/1_permissions.md` … `4_researcher.md`, `terraform/2_sagemaker` … `4_researcher`).
> 🎬 Video: [`prod_w3.mp4`](../assets/videos/prod_w3.mp4)

![Same container, three clouds](../assets/gifs/p10_multicloud.gif)

## Words decoded
| Term | Plain English meaning | In this course |
|---|---|---|
| **Semgrep** | "semantic grep": search code by meaning | static scanner the Cyber agent calls through MCP |
| **Static analysis** | reading code without running it | finds security bugs in `airline.py` |
| **Subscription** (Azure) | your paid membership = billing boundary | holds resource groups |
| **Resource group** (Azure) | a folder | `cyber-analyzer-rg` |
| **Project** (GCP) | a folder with a globally unique ID | `cyber-analyzer-123456` (use the **ID**, not the name) |
| **Embedding** | putting meaning into numbers | `all-MiniLM-L6-v2` → 384 numbers |
| **Vector** | an arrow (a list of numbers) pointing to a meaning | stored in S3 Vectors |
| **Cosine** (similarity) | compares the *direction* of two arrows | index distance metric |
| **Endpoint** (SageMaker) | the door where the model takes requests | `alex-embedding-endpoint` |
| **Ingest** | Latin *ingerere* "carry in" → swallow food | push documents into the knowledge base |

## Days 1–2 · Cybersecurity Analyzer on Azure and GCP
**The app:** Next.js static export served by FastAPI, an OpenAI Agents SDK agent that uses the **Semgrep MCP server**, one container on port 8000. Test file `airline.py` (deliberately insecure).
```bash
# .env in the project root: OPENAI_API_KEY, SEMGREP_APP_TOKEN (Semgrep token scopes: Agent (CI) + Web API)
cd backend && uv run server.py          # + cd frontend && npm run dev → http://localhost:3000
docker build -t cyber-analyzer .
docker run --rm --name cyber-analyzer -p 8000:8000 --env-file .env cyber-analyzer
```
Lessons in `CLAUDE.md`: MCP pinned to `1.12.2` (1.12.3 broke `semgrep-mcp`); **Semgrep needs 2 GiB RAM + 1 vCPU** or it is killed with SIGKILL (-9).

### Azure (Day 1)
1. Free account ($200 credit for 30 days; students $100 without a card). Budget `Monthly-Training-Budget` $10, alerts 50/80/100%.
2. Hierarchy: **Account → Subscription (billing) → Resource group (folder) → Resources**. Create `cyber-analyzer-rg`.
3. CLI: `az login`, `az account show`. **Register resource providers once** (AWS has no equivalent step):
```bash
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights
az provider show --namespace Microsoft.App --query "registrationState" -o tsv   # → Registered
```
4. Deploy:
```bash
export $(cat .env | xargs)
cd terraform/azure && terraform init && terraform workspace new azure
terraform apply -var="openai_api_key=$OPENAI_API_KEY" -var="semgrep_app_token=$SEMGREP_APP_TOKEN"
terraform output app_url
```
`main.tf` creates: **ACR** (Basic, name = project + 6 random chars, globally unique) → Docker build/push (`linux/amd64`) → **Log Analytics** workspace → **Container App Environment** → **Container App** (`cpu = 1.0`, `memory = "2.0Gi"`, `min_replicas = 0`, `max_replicas = 1`, ingress on 8000). Logs: `az containerapp logs show --name cyber-analyzer --resource-group cyber-analyzer-rg --follow`.

### GCP (Day 2)
1. Free trial **$300 for 90 days** and **no auto-charge** afterwards. Budget $10 (50/90/100%).
2. Hierarchy: **Account → (Organization) → Billing account → Project → Resources**.
3. `gcloud init`, then **enable APIs** per project. Auth for Terraform and Docker:
```bash
export TF_VAR_project_id="cyber-analyzer-123456"
gcloud auth application-default login          # credentials Terraform uses (ADC)
gcloud auth application-default set-quota-project $TF_VAR_project_id
gcloud auth configure-docker
cd terraform/gcp && terraform init && terraform workspace new gcp && terraform apply -var=…
terraform output service_url
```
`main.tf`: `google_project_service` (run, artifactregistry, cloudbuild) → **Artifact Registry** repo → Docker build/push to `<region>-docker.pkg.dev/...` → **Cloud Run** (`cpu "1"`, `memory "2Gi"`, `minScale 0`, `maxScale 1`) → `google_cloud_run_service_iam_member` role `roles/run.invoker` for **`allUsers`** (= public).
> ⚠️ The guide text says "Container Registry/gcr.io", but the current `main.tf` uses **Artifact Registry**.
> ⚠️ Google Workspace accounts may block `allUsers` (org policy *Domain restricted sharing*) → ask an admin, or `gcloud run services proxy cyber-analyzer --region=us-central1`.

### Azure vs GCP (from the guide)
| | Azure Container Apps | Google Cloud Run |
|---|---|---|
| Cold start | ~30 s | ~5–10 s |
| Scale to zero | "sort of" | yes |
| Pricing | per vCPU/memory allocated | per request + compute time |
| Registry | separate (ACR) | Artifact Registry |
| Free tier | limited | 2M requests/month |

Always `terraform destroy -var=…` after the lab (ACR Basic is ~$5/month even idle).

## Day 3 · Alex begins: permissions + SageMaker
**Alex** = **A**gentic **L**earning **E**quities e**X**plainer, a multi-agent SaaS financial planner (capstone for Weeks 3–4). Tip from every guide: ask your AI coding agent to read `gameplan.md` first, then always ask it for the **root cause and evidence**.

**Guide 1 · Permissions** — as root: custom policy `AlexS3VectorsAccess` (`s3vectors:*`), group **`AlexAccess`** (`AmazonSageMakerFullAccess`, `AmazonBedrockFullAccess`, `CloudWatchEventsFullAccess`, `AlexS3VectorsAccess`), add `aiengineer`, sign out/in, check `aws sagemaker list-endpoints`. `.env` (for Python) vs `terraform.tfvars` (for Terraform) — both gitignored.

**Guide 2 · SageMaker serverless endpoint** (`terraform/2_sagemaker`)
```hcl
resource "aws_sagemaker_model" "embedding_model" {
  name               = "alex-embedding-model"
  execution_role_arn = aws_iam_role.sagemaker_role.arn
  primary_container {
    image       = var.sagemaker_image_uri                # HuggingFace inference container
    environment = { HF_MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2", HF_TASK = "feature-extraction" }
  }
}
resource "aws_sagemaker_endpoint_configuration" "serverless_config" {
  production_variants {
    model_name = aws_sagemaker_model.embedding_model.name
    serverless_config {
      memory_size_in_mb = 3072
      max_concurrency   = 2    # kept low to stay inside the quota
    }
  }
}
resource "time_sleep" "wait_for_iam_propagation" { create_duration = "15s" }
```
```bash
aws sagemaker-runtime invoke-endpoint --endpoint-name alex-embedding-endpoint \
  --content-type application/json --body fileb://vectorize_me.json --output json /dev/stdout   # → 384 floats
```
- Serverless: scales to zero, ~$1–2/month vs $50–100 always-on; cold start 10–60 s; creation 3–5 min (don't interrupt → else `terraform import`).
- **SageMaker vs Bedrock:** SageMaker = host *your own / fine-tuned / specific* model, pay for compute, full MLOps (registry, monitoring, drift). Bedrock = call big foundation models by API, pay per token.
- **Model drift** = performance drops because real inputs move away from training data; SageMaker Model Monitor can detect it.

## Day 4 · Guide 3: ingest pipeline + S3 Vectors
![Research pipeline](../assets/gifs/p07_alex_research.gif)
1. Console → S3 → **Vector buckets** → `alex-vectors-<account-id>`; index **`financial-research`, dimension 384, Cosine**.
2. `cd backend/ingest && uv run package.py` → `lambda_function.zip`.
3. `terraform/3_ingestion`: Lambda `ingest_s3vectors.lambda_handler` (python3.12, 60 s) + **REST API Gateway** `POST /ingest` with `api_key_required = true` + usage plan (quota 10,000, rate 100, burst 200).
4. `.env`: `VECTOR_BUCKET`, `ALEX_API_ENDPOINT`, `ALEX_API_KEY` (`aws apigateway get-api-key --api-key ID --include-value --query 'value' --output text`).
5. Test: `uv run test_ingest_s3vectors.py`, `uv run test_search_s3vectors.py`, or `curl -X POST $ALEX_API_ENDPOINT -H "x-api-key: $ALEX_API_KEY" -d '{"text": "...", "metadata": {"source": "api_test"}}'`.
- Guide's estimate: OpenSearch Serverless ~$200–300/month vs S3 Vectors ~$20–30 → "90% cheaper".

## Day 5 · Guide 4: the Researcher agent
> 🔄 **Changed since the videos:** the researcher now runs as a **Lambda container with a public Function URL**, not App Runner. Region and model come from Terraform variables, not hard-coded edits.

| Variable (`terraform/4_researcher`) | Default | Note |
|---|---|---|
| `bedrock_region` | `us-west-2` | gpt-oss models are only there; cross-region calls are fine |
| `researcher_model` | `bedrock/converse/openai.gpt-oss-120b-1:0` | or `bedrock/us.amazon.nova-pro-v1:0` — **Nova Lite can't do tools/MCP** |
| `scheduler_enabled` | `false` | true → EventBridge `rate(2 hours)` |
| `researcher_image_uri` | `""` | written by `deploy.py`; empty = function not created yet (`count`) |

```bash
cd backend/researcher && uv run deploy.py
# 1. terraform apply -target ECR repo + repo policy   2. docker build linux/amd64, tag deploy-<timestamp>
# 3. push   4. write researcher.auto.tfvars.json   5. terraform apply   6. print researcher_url
uv run test_research.py "Tesla competitive advantages"     # 20–30 s
cd ../ingest && uv run test_search_s3vectors.py "electric vehicle market"
```
- Container includes Node + `@playwright/mcp` + Chromium → the agent can browse.
- `OPENAI_API_KEY` is only for **tracing**; Bedrock is authorised by IAM.
- LiteLLM reads **`AWS_REGION_NAME`** (boto3 reads `AWS_REGION`) — server.py sets all three.
- Scheduler path: EventBridge → small Lambda → researcher, because EventBridge API destinations time out after 5 s and research takes 30–60 s.

## ✅ Recall check
1. One-time switch you must flip in Azure? In GCP?
2. Why does the Cyber container need 2 GiB?
3. What must match between the embedding model and the vector index?
4. SageMaker or Bedrock for a specific open embedding model? Why?
5. Why can't Nova Lite run the researcher?
6. Why is there a Lambda between EventBridge and the researcher?

<details><summary>Answers</summary>

1. Register resource providers; enable APIs. 2. Semgrep rule loading is memory-heavy (1 GiB → SIGKILL). 3. Dimension (384). 4. SageMaker: you host the exact model you choose. 5. It doesn't support the tool calling MCP needs. 6. EventBridge API destinations time out at 5 s; research takes 30–60 s.
</details>
