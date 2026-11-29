# Week 1 · Ship a SaaS: Vercel → Clerk → MediNotes → one container on AWS Lambda

> 📂 **Repo:** `ed-donner/production` → `week1/day1.md` … `day5.md`, plus `community_contributions/jwt_token_60s_fix.md`.
> 🎬 Video: [`prod_w1.mp4`](../assets/videos/prod_w1.mp4)

![One container on Lambda](../assets/gifs/p01_lambda_container.gif)

## Words decoded (plain English first)
| Term | Plain English meaning | In this course |
|---|---|---|
| **Deploy** | to send soldiers to their positions | put your code on a server where anyone can reach it |
| **Serverless** | "no server *you* look after" (servers still exist) | Vercel / Lambda run your code only when a request comes |
| **Cold start** | a car engine on a winter morning: slow first start | first request after idle is slower (Lambda: 10–30 s here) |
| **Streaming (SSE)** | a tap that keeps flowing vs. a bucket handed over at once | Server-Sent Events: the server keeps sending `data: …` lines |
| **JWT** (JSON Web Token) | a signed ID card | Clerk gives the browser a token; the backend checks the signature |
| **JWKS** (JSON Web Key Set) | the public stamp the ID-card office shows everyone | Clerk's public keys; FastAPI uses them to verify JWTs offline |
| **Container** | a lunch box: food + plate + fork packed together | your code + Python + libraries in one Docker image |
| **Registry** (ECR) | a library shelf for lunch boxes | where Docker images are stored on AWS |
| **Adapter** | a travel plug converter | Lambda Web Adapter converts Lambda events ↔ HTTP |
| **Concurrency** | "running together at the same time" | how many copies of your function run at once |

## Day 1 · Instant deploy on Vercel
```python
# instant.py
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def instant():
    return "Live from production!"
```
```json
// vercel.json
{"builds": [{"src": "instant.py", "use": "@vercel/python"}],
 "routes": [{"src": "/(.*)", "dest": "instant.py"}]}
```
- `npm install -g vercel` → `vercel login` → `vercel .` (preview) → `vercel --prod`.
- Part 2 adds OpenAI: `vercel env add OPENAI_API_KEY`, returns `HTMLResponse`, `reply.replace("\n", "<br/>")`.
- ⚠️ OpenAI: $5 minimum credit, keep **Auto Recharge off**. Vercel Python supports 3.9–3.12.

## Day 2 · SaaS: Next.js (Pages Router) + FastAPI on Vercel
```bash
npx create-next-app saas --ts --eslint --tailwind --no-src-dir --no-app   # --no-app = Pages Router
```
- Delete `pages/api`; put the Python in **`api/index.py`** at the root + `requirements.txt` → Vercel detects it (no `vercel.json`).
- `npm run dev` does **not** run the Python backend → test on the deployed URL.

**Streaming = SSE**
```python
return StreamingResponse(event_stream(), media_type="text/event-stream")
# each chunk:  yield f"data: {line}\n\n"
```
```ts
const evt = new EventSource('/api');
evt.onmessage = (e) => { buffer += e.data; setIdea(buffer); };
```
- Render with `react-markdown` + `remark-gfm` + `remark-breaks`, styles from `@tailwindcss/typography` (`prose`).

## Day 3 · Clerk: sign-in, then billing
```bash
npm install @clerk/nextjs @microsoft/fetch-event-source   # EventSource cannot send headers!
```
`.env.local`: `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (pk_…), `CLERK_SECRET_KEY`, `CLERK_JWKS_URL`.

```tsx
// pages/_app.tsx
<ClerkProvider {...pageProps}><Component {...pageProps} /></ClerkProvider>

// product.tsx — send the JWT with the stream request
const { getToken } = useAuth();
const jwt = await getToken();
fetchEventSource('/api', { headers: { Authorization: `Bearer ${jwt}` }, onmessage(ev) { ... } });
```
```python
# api/index.py — verify the JWT with Clerk's public keys
clerk_config = ClerkConfig(jwks_url=os.getenv("CLERK_JWKS_URL"))
clerk_guard = ClerkHTTPBearer(clerk_config)

@app.get("/api")
def idea(creds: HTTPAuthorizationCredentials = Depends(clerk_guard)):
    user_id = creds.decoded["sub"]   # who is calling
```
**Clerk v7 changes (in `AGENTS.md`, after the videos):** `SignedIn` → `<Show when="signed-in">`, `SignedOut` → `<Show when="signed-out">`, `Protect plan=` → `<Show when={{ plan: 'premium_subscription' }} fallback={<PricingTable />}>`, `afterSignOutUrl` removed from `UserButton`.

**Billing:** Configure → Billing → Subscription Plans → plan key `premium_subscription`. Several tiers: `when={(has) => has({plan: 'basic_plan'}) || has({plan: 'premium_plan'})}`.

⚠️ **Traps**
- 403 after about a minute = **Clerk JWTs expire after 60 s**. Fix: on 403, abort and reconnect with a fresh `getToken()` (`community_contributions/jwt_token_60s_fix.md`).
- Clerk's Vercel integration may create `CLERK_PUBLISHABLE_KEY` (wrong name) → the sign-in button never appears. It must be `NEXT_PUBLIC_…`.
- `NEXT_PUBLIC_` values are **baked in at build time** → redeploy after changing them.

## Day 4 · MediNotes Pro (healthcare consultation assistant)
```python
class Visit(BaseModel):
    patient_name: str
    date_of_visit: str
    notes: str

@app.post("/api")   # GET → POST, because we now send a body
def consultation_summary(visit: Visit, creds = Depends(clerk_guard)): ...
```
- System prompt asks for exactly 3 headings: *Summary of visit for the doctor's records* · *Next steps for the doctor* · *Draft of email to patient in patient-friendly language*.
- Frontend: `react-datepicker`; `fetchEventSource('/api', { method: 'POST', body: JSON.stringify({...}), signal: controller.signal })`.
- "Method not allowed" → both sides must use POST.
- Course note: a demo only. Real health data needs HIPAA compliance, encryption, audit logs, access control, retention and consent.

## Day 5 · AWS: one Docker container on Lambda ⭐ (hard part)
> 🔄 **Changed since the videos:** App Runner **closed to new customers on 30 April 2026**. The course now uses **Lambda + Lambda Web Adapter + Function URL**. ECS Express Mode was rejected: its load balancer costs about **$16–20/month even when idle**, and it can't scale to zero.

### Account setup (do it once, carefully)
1. Sign up with the **advanced** flow (`signin.aws.amazon.com/signup?request_type=register`), choose the **Paid plan** (the "Free plan" account can't create IAM users/groups the way the course needs), Personal, Basic Support.
2. Root user → **MFA**.
3. Budgets: **$1 early-warning, $5 caution, $10 stop** (Monthly cost budget template).
4. IAM user **`aiengineer`** + group **`BroadAIEngineerAccess`** with: `AWSLambda_FullAccess`, `AmazonEC2ContainerRegistryFullAccess`, `CloudWatchLogsFullAccess`, `IAMUserChangePassword`, `IAMFullAccess` (Lambda needs to create its execution role). → see [IAM deep dive](iam-deep-dive.md)
5. Access key for the CLI → `aws configure` (key, secret, region, `json`).

### The container
```dockerfile
# Stage 1: build the static Next.js site
FROM node:22-alpine AS frontend-builder
ARG NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
ENV NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=$NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
RUN npm ci && npm run build            # next.config: output: 'export' → out/

# Stage 2: Python + the adapter
FROM python:3.12-slim
COPY --from=public.ecr.aws/awsguru/aws-lambda-adapter:1.0.0 /lambda-adapter /opt/extensions/lambda-adapter
ENV PORT=8000
ENV AWS_LWA_INVOKE_MODE=response_stream
COPY api/server.py .
COPY --from=frontend-builder /app/out ./static
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```
- FastAPI serves both: `/api/consultation`, `/health`, and **last** `app.mount("/", StaticFiles(directory="static", html=True))` (mount last or it swallows the API routes).
- The adapter is **inert locally**, so the same image runs with `docker run -p 8000:8000 …`.

### Push to ECR
```bash
aws ecr get-login-password --region $DEFAULT_AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com
docker build --platform linux/amd64 --provenance=false --build-arg NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=$NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY -t consultation-app .
docker tag consultation-app:latest $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com/consultation-app:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$DEFAULT_AWS_REGION.amazonaws.com/consultation-app:latest
```
⚠️ Apple Silicon without `--platform linux/amd64` → `exec format error`.

### Lambda settings (memorise this table)
| Setting | Value | Why |
|---|---|---|
| Package | Container image | up to 10 GB |
| Memory / Timeout | 1024 MB / 300 s | LLM answers take time |
| Env vars | `CLERK_SECRET_KEY`, `CLERK_JWKS_URL`, `OPENAI_API_KEY` | publishable key is already baked in |
| **Reserved concurrency** | **4** | a free ceiling; extra requests get HTTP 429 |
| Provisioned concurrency | **never** | you pay while it sits idle |
| Function URL auth | **NONE** | Clerk JWT does the auth; `AWS_IAM` would block browsers |
| **Invoke mode** | **RESPONSE_STREAM** | `BUFFERED` = the whole answer arrives at once |

- Free tier (forever): 1,000,000 requests + 400,000 GB-seconds per month.
- Pushing the same `:latest` tag **does not** update Lambda → `aws lambda update-function-code --function-name consultation-app --image-uri …:latest`.
- Emergency brake: Actions → **Throttle** (reserved concurrency 0).

## 🧠 Memory hooks (my tricks, not from the course)
- **"Build → Push → Point"**: build the image, push to ECR, point Lambda at it (and point again after every push).
- **S-R-A** for Lambda settings: **S**tream mode, **R**eserved 4, **A**uth NONE.
- JWT = **J**ust **W**ho **T**his is.

## ✅ Recall check (answer without looking)
1. Why does the frontend use `fetchEventSource` instead of `EventSource`?
2. What does JWKS let the backend do without calling Clerk each time?
3. Why is the Function URL auth type NONE, and what protects the API then?
4. Which Lambda setting makes words stream, and what happens with the other option?
5. You pushed a new image with the same tag and nothing changed. Why, and what's the fix?
6. Why did the course stop using App Runner, and why not ECS Express Mode?

<details><summary>Answers</summary>

1. `EventSource` can't send an `Authorization` header. 2. Verify the JWT signature with Clerk's public keys. 3. Browsers can't sign AWS IAM requests; the Clerk JWT check in FastAPI protects it. 4. Invoke mode RESPONSE_STREAM; BUFFERED sends everything at the end. 5. Lambda pinned the old image digest; run `update-function-code` (or Deploy new image). 6. App Runner closed to new customers (30 Apr 2026); ECS Express creates a load balancer that costs ~$16–20/month even idle.
</details>
