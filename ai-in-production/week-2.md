# Week 2 · The Digital Twin: serverless AWS → Bedrock → Terraform → CI/CD

> 📂 **Repo:** `ed-donner/production` → `week2/day1.md` … `day5.md`, project folder `twin/` (backend, frontend, memory, terraform, scripts).
> 🎬 Video: [`prod_w2.mp4`](../assets/videos/prod_w2.mp4) · Deep dives: [IAM](iam-deep-dive.md) · [Terraform](terraform-deep-dive.md)

![Twin on AWS](../assets/gifs/p03_twin_aws.gif)

## Words decoded (plain English first)
| Term | Plain English meaning | In this course |
|---|---|---|
| **Digital twin** | your copy in a mirror | a chatbot that answers as *you* (from `me.txt`, LinkedIn PDF, facts) |
| **CDN** (Content Delivery Network) | small shops near customers instead of one big warehouse | CloudFront caches your site at "edge" locations |
| **Origin** | where something comes from | the S3 bucket (or API) CloudFront fetches from |
| **CORS** (Cross-Origin Resource Sharing) | a guest list at the door | the API says which websites may call it |
| **Mangum** | (a library name) an adapter | turns an API Gateway event into an ASGI request for FastAPI |
| **Bedrock** | the solid rock everything stands on | AWS's managed foundation-model service |
| **Infrastructure as Code** | a recipe instead of cooking from memory | Terraform files describe the cloud setup |
| **Workspace** | separate desks for separate jobs | one Terraform state per environment (dev/test/prod) |
| **CI/CD** | Continuous Integration / Continuous Delivery: an assembly line | GitHub Actions deploys on every push |
| **OIDC** (OpenID Connect) | showing a passport instead of carrying the house keys | GitHub proves who it is; AWS gives short-lived keys |

## Day 1 · Local twin with memory
- **App Router** this week (`app/page.tsx`, React Server Components by default) vs Pages Router in Week 1.
```bash
npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir
cd backend && uv init --bare && uv python pin 3.12 && uv add -r requirements.txt
uv run uvicorn server:app --reload
```
- `ChatRequest(message, session_id: Optional)`, `ChatResponse(response, session_id)`; `session_id = request.session_id or str(uuid.uuid4())`.
- Without memory: "My name is Alex" → "What's my name?" → it forgets (the API is stateless).
- With memory: `../memory/{session_id}.json` via `load_conversation` / `save_conversation`.

## Day 2 · Deploy by hand: Lambda + API Gateway + S3 + CloudFront ⭐
**Context:** `data/facts.json`, `summary.txt`, `style.txt`, `linkedin.pdf` (read with `pypdf`). `context.py` adds 3 rules: don't invent facts, refuse jailbreaks ("ignore previous instructions"), stay professional.

```python
# lambda_handler.py
from mangum import Mangum
from server import app
handler = Mangum(app)      # Lambda handler = "lambda_handler.handler"
```
- Memory moves to S3 (`USE_S3=true`, `S3_BUCKET`): `get_object` (missing key → `[]`) and `put_object`; keeps the last 10 messages.
- `deploy.py` builds the zip **inside the Lambda Docker image** (`public.ecr.aws/lambda/python:3.12`, `--platform linux/amd64`) so compiled libraries match Lambda's Linux.
- IAM group **`TwinAccess`**: `AWSLambda_FullAccess`, `AmazonS3FullAccess`, `AmazonAPIGatewayAdministrator`, `CloudFrontFullAccess`, `IAMFullAccess`, `AmazonDynamoDBFullAccess_v2` (used later for the state lock).

| Service | Key settings |
|---|---|
| Lambda `twin-api` | Python 3.12, x86_64, handler `lambda_handler.handler`, timeout 30 s, env `OPENAI_API_KEY`, `CORS_ORIGINS`, `USE_S3`, `S3_BUCKET` |
| Execution role | attach `AmazonS3FullAccess` (the **function** needs S3, not just you) |
| S3 memory bucket | private, name globally unique |
| S3 frontend bucket | Block public access **off**, static website hosting `index.html`/`404.html`, bucket policy `s3:GetObject` for `"*"` |
| API Gateway (HTTP API) | routes `ANY /{proxy+}`, `GET /`, `GET /health`, `POST /chat`, `OPTIONS /{proxy+}`; CORS: click **Add** for every value |
| CloudFront | **Pay as you go** plan; origin = S3 **website** endpoint; origin protocol **HTTP only**; viewer: redirect HTTP→HTTPS; root object `index.html`; no WAF |

⚠️ **The traps Ed shouts about**
- CloudFront **free plan** can't be deleted until the subscription is cancelled — "It's a trap!!"
- Origin protocol HTTPS → **504** (S3 website endpoints speak only HTTP).
- `CORS_ORIGINS` must be exactly `https://xxxx.cloudfront.net` — starts with `https://`, **no trailing slash**.
- "Missing Authentication Token" from API Gateway usually means **wrong path**, not auth.
- Changed site not showing? CloudFront → Invalidation `/*`.
- Costs: Lambda & API Gateway 1M requests free; S3 ~$0.023/GB; CloudFront 1 TB free → under $5/month.

## Day 3 · OpenAI → AWS Bedrock (Nova)
- Bedrock = many foundation models behind one AWS API, billed per request, secured by IAM (no API key).
- Nova **Micro** (fastest/cheapest), **Lite** (balanced), **Pro** (most capable).
> 🔄 **Changed since the videos (2026):** no more "request model access" — Bedrock uses **quotas**. Use the cross-region profile **`global.amazon.nova-2-lite-v1:0`**; fallbacks `us.` / `eu.` / `ap.` prefixes. Bedrock's region may differ from Lambda's.
```python
bedrock_client = boto3.client(service_name="bedrock-runtime", region_name=os.getenv("DEFAULT_AWS_REGION", "us-east-1"))
response = bedrock_client.converse(
    modelId=os.getenv("BEDROCK_MODEL_ID", "global.amazon.nova-2-lite-v1:0"),
    messages=[{"role": "user", "content": [{"text": user_message}]}],
    inferenceConfig={"maxTokens": 2000, "temperature": 0.7, "topP": 0.9},
)
text = response["output"]["message"]["content"][0]["text"]
```
- Errors: `ValidationException` → 400, `AccessDeniedException` → 403.
- Attach `AmazonBedrockFullAccess` to the Lambda **execution role**; update code with `aws lambda update-function-code --function-name twin-api --zip-file fileb://lambda-deployment.zip`.
- CloudWatch: Lambda Invocations/Duration/Errors/Throttles; `AWS/Bedrock` InvocationLatency, InputTokenCount, OutputTokenCount.

## Day 4 · Terraform ⭐⭐ (the most important day)
Full explanation → **[Terraform deep dive](terraform-deep-dive.md)**. The shape of `twin/terraform/`:

| File | Holds |
|---|---|
| `versions.tf` | Terraform ≥ 1.0, provider `hashicorp/aws ~> 6.0`, second provider alias `us_east_1` (ACM certs for CloudFront must be in us-east-1) |
| `variables.tf` | `project_name` (regex `^[a-z0-9-]+$`), `environment` (dev/test/prod), `bedrock_model_id`, `lambda_timeout`, throttles, `use_custom_domain` |
| `main.tf` | buckets, IAM role, Lambda, HTTP API, CloudFront, optional Route 53 + ACM |
| `outputs.tf` | `api_gateway_url`, `cloudfront_url`, bucket names, `lambda_function_name` |
| `terraform.tfvars` / `prod.tfvars` | values per environment |

```bash
./scripts/deploy.sh dev      # package → init → workspace → apply → build frontend → s3 sync
./scripts/deploy.sh test     # a full separate copy: twin-test-api, twin-test-memory, …
./scripts/destroy.sh dev     # empty buckets first, then terraform destroy
```

## Day 5 · CI/CD: GitHub Actions + remote state + OIDC ⭐⭐
![OIDC and remote state](../assets/gifs/p05_oidc_remote_state.gif)

1. **Remote state** (run once with `backend-setup.tf`, then delete the file): S3 bucket `twin-terraform-state-<account>` (versioning, AES256, public access blocked) + DynamoDB table `twin-terraform-locks` (`PAY_PER_REQUEST`, hash key `LockID`).
2. Scripts now init with:
```bash
terraform init -input=false \
  -backend-config="bucket=twin-terraform-state-${AWS_ACCOUNT_ID}" \
  -backend-config="key=${ENVIRONMENT}/terraform.tfstate" \
  -backend-config="region=${AWS_REGION}" \
  -backend-config="dynamodb_table=twin-terraform-locks" \
  -backend-config="encrypt=true"
```
   and `backend.tf` is just `terraform { backend "s3" {} }` (a *partial* config filled at init).
3. **OIDC** (`github-oidc.tf`, applied once): provider `https://token.actions.githubusercontent.com`, audience `sts.amazonaws.com`; role `github-actions-twin-deploy` trusted only for `repo:<owner>/<repo>:*`. Details → [IAM deep dive §5](iam-deep-dive.md#5-oidc-github-actions-without-stored-keys-).
4. GitHub secrets: `AWS_ROLE_ARN`, `DEFAULT_AWS_REGION`, `AWS_ACCOUNT_ID`.
5. `.github/workflows/deploy.yml` (simplified excerpt; the real file nests steps under `jobs:` and adds Python, uv, Node, outputs and a CloudFront invalidation):
```yaml
on:
  push: { branches: [main] }
  workflow_dispatch:
    inputs:
      environment: { type: choice, options: [dev, test, prod] }
permissions:
  id-token: write     # lets the job ask GitHub for an OIDC token
  contents: read
steps:
  - uses: actions/checkout@v4
  - uses: aws-actions/configure-aws-credentials@v4
    with: { role-to-assume: "${{ secrets.AWS_ROLE_ARN }}", aws-region: "${{ secrets.DEFAULT_AWS_REGION }}" }
  - uses: hashicorp/setup-terraform@v3
    with: { terraform_wrapper: false }   # raw outputs for scripts
  - run: ./scripts/deploy.sh ${{ github.event.inputs.environment || 'dev' }}
```
6. `destroy.yml`: manual run that asks you to **type the environment name** to confirm.

> 🔄 **Changed since the videos:** for repos created after **15 July 2026**, GitHub's OIDC `sub` claim includes numeric IDs, so the trust policy also allows `repo:owner@*/repo@*:*`.

**Cleanup check:** after destroying, only the state bucket (~$0.02/month), lock table and IAM role remain (< $0.05/month). Find leftovers with Resource Explorer `tag.Project:twin`, Tag Editor, Cost Explorer. Stuck lock → `terraform force-unlock LOCK_ID`.

## 🧠 Memory hooks (my tricks)
- **"Pages from the shop, answers from the kitchen"**: CloudFront+S3 = shop window; API Gateway+Lambda = kitchen.
- CloudFront traps = **"P-H-S"**: **P**ay-as-you-go plan, **H**TTP-only origin, no trailing **S**lash.
- Day 5 = **"Passport, not keys"** (OIDC).

## ✅ Recall check
1. Why does `deploy.py` build the zip inside a Docker container?
2. What does Mangum do?
3. Your twin answers on localhost but CloudFront shows 504. First thing to check?
4. Why does the Lambda execution role need Bedrock/S3 policies when your user already has them?
5. What two AWS resources make remote state safe for a team, and what does each do?
6. What does `permissions: id-token: write` enable?

<details><summary>Answers</summary>

1. Compiled packages must match Lambda's Linux x86_64. 2. Converts the API Gateway event into an ASGI request for FastAPI. 3. Origin protocol must be HTTP only (S3 website endpoint). 4. The function runs as its role, not as you. 5. S3 bucket stores the state (versioned, encrypted); DynamoDB table holds the lock so only one apply runs. 6. The workflow can request an OIDC token to swap for AWS role credentials.
</details>
