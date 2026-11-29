# ⭐ Deep dive · Terraform (Infrastructure as Code)

> Terraform appears in Week 2 (Twin), Week 3 (Azure + GCP) and Weeks 3–4 (seven Alex folders). Learn it once here.
> 🎬 Video: [`prod_terraform.mp4`](../assets/videos/prod_terraform.mp4)

![Terraform flow](../assets/gifs/p04_terraform_flow.gif)

## Words decoded
| Term | English root → picture | Meaning |
|---|---|---|
| **Terraform** | Latin *terra* "earth" + *forma* "shape" → shaping a planet | a tool that shapes cloud infrastructure from text |
| **Declarative** | "declare" = state what you want | you write the *end result*, Terraform works out the steps |
| **Provider** | one who *provides* | a plugin that knows one cloud's API (`hashicorp/aws`, `azurerm`, `google`, `docker`) |
| **Resource** | a *source* of supply | one thing to create: a bucket, a Lambda, a role |
| **Data source** | read-only lookup | `data "aws_caller_identity" "current"` reads your account ID |
| **State** | the *state* (condition) of things | `terraform.tfstate`: map of code names → real cloud IDs |
| **Plan** | an architect's drawing before building | preview: `+` create, `~` change, `-` destroy |
| **Apply** | apply paint to a wall | make the plan real |
| **Workspace** | separate desks | separate state per environment |
| **Backend** | the back room where records are kept | where state is stored (local file or S3) |
| **Taint** | a stain → "this one is spoiled" | mark a resource to be rebuilt next apply |
| **Drift** | a boat drifting off course | real cloud no longer matches the code |

## 1. Why (Week 2 Day 4)
Manual console work: can't review, can't repeat exactly, easy to forget a resource that keeps billing. Infrastructure as Code: **version-controlled, reviewed, automated, repeatable**, and one command destroys everything.

## 2. The lifecycle — mnemonic **I-P-A-D** (mine)
```bash
terraform init      # download providers, set up the backend
terraform plan      # compare code with state → show + ~ -
terraform apply     # do it (type yes, or -auto-approve in scripts)
terraform destroy   # remove everything in this state
terraform output    # show outputs  (-raw name for scripts)
```
Other daily commands: `terraform show`, `terraform state list`, `terraform workspace list/new/select/show/delete`, `terraform fmt`, `terraform validate` *(last two: general knowledge)*.

## 3. The language: patterns used in this course
```hcl
terraform {
  required_version = ">= 1.0"
  required_providers { aws = { source = "hashicorp/aws", version = "~> 6.0" } }   # ~> 6.0 = any 6.x
}
provider "aws" {}                                         # uses your `aws configure` credentials
provider "aws" {                                          # ACM certs for CloudFront live in us-east-1
  alias  = "us_east_1"
  region = "us-east-1"
}

data "aws_caller_identity" "current" {}

locals {
  name_prefix = "${var.project_name}-${var.environment}"   # twin-dev, twin-prod …
  common_tags = { Project = var.project_name, Environment = var.environment, ManagedBy = "terraform" }
}

variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "Environment must be one of: dev, test, prod."
  }
}

resource "aws_s3_bucket" "memory" {
  bucket = "${local.name_prefix}-memory-${data.aws_caller_identity.current.account_id}"  # globally unique
  tags   = local.common_tags
}

output "api_gateway_url" { value = aws_apigatewayv2_api.main.api_endpoint }
```
| Pattern | Where in the course | What it does |
|---|---|---|
| `source_code_hash = filebase64sha256(zip)` | Twin Lambda | new zip → Lambda redeploys |
| `count = var.use_custom_domain ? 1 : 0` | Twin domain, Alex researcher (`researcher_deployed`), scheduler | switch a resource on/off |
| `for_each = toset(["planner", …])` | Alex agents: S3 objects, log groups | one block → many resources |
| `depends_on = [...]` | bucket policy after public-access block; SageMaker endpoint after `time_sleep` | force order |
| `jsonencode({...})` | every IAM policy | write JSON policies in HCL |
| `-target=resource.name` | Twin backend setup, Alex researcher ECR first | apply only part |
| `terraform_remote_state` | Alex `7_frontend` reads `../5_database` and `../6_agents` local state | use outputs of another folder |
| `sensitive = true` | Cyber API keys | hide values in output |
| `TF_VAR_project_id` env var | Cyber GCP | Terraform reads `TF_VAR_<name>` as a variable |
| `*.auto.tfvars.json` | Alex researcher `deploy.py` writes the image URI | auto-loaded variable file |

## 4. State ⭐ (the part people get wrong)
- State = Terraform's **memory**: which real resource belongs to which block. Plan compares *code* ↔ *state* (and refreshes from the cloud).
- **Never commit** `*.tfstate` (can contain secrets), `.terraform/`. `.gitignore` in Week 2 also ignores `*.tfvars` except `terraform.tfvars` and `prod.tfvars`.
- Lost state or interrupted apply → "already exists" errors → **`terraform import <address> <id>`** (Twin: `terraform import aws_lambda_function.api twin-dev-api`; SageMaker: `terraform import aws_sagemaker_endpoint.embedding_endpoint alex-embedding-endpoint`).

### Local vs remote state
| | Local (Alex, Cyber, Twin Day 4) | Remote (Twin Day 5) |
|---|---|---|
| Where | `terraform.tfstate` in the folder (workspaces: `terraform.tfstate.d/<ws>/`) | S3 `twin-terraform-state-<acct>`, key `<env>/terraform.tfstate` |
| Locking | none | DynamoDB `twin-terraform-locks` (`LockID`) |
| Shared with CI | ❌ | ✅ laptop **and** GitHub Actions |
| Config | nothing | `backend "s3" {}` + `-backend-config=…` at init |
| Stuck lock | — | `terraform force-unlock LOCK_ID` |

Chicken-and-egg: the state bucket can't store its own creation state → create it **once** with `backend-setup.tf` in the default workspace (`-target=…`), then delete that file.

## 5. Workspaces = environments (Week 2)
```bash
terraform workspace new test       # or: select test
terraform apply -var="environment=test" -var="project_name=twin"
# → twin-test-api, twin-test-memory-<acct>, its own CloudFront…
terraform workspace select default && terraform workspace delete test   # after destroy
```
`deploy.sh dev|test|prod` wraps: package Lambda → init → select/new workspace → apply (`-var-file=prod.tfvars` for prod) → read outputs → write `NEXT_PUBLIC_API_URL` to `frontend/.env.production` → `npm run build` → `aws s3 sync ./out s3://bucket --delete`.
`destroy.sh` must **empty buckets first** (`aws s3 rm s3://bucket --recursive`) — Terraform can't delete non-empty buckets.

## 6. Folder-per-part (Alex, Weeks 3–4)
`terraform/2_sagemaker`, `3_ingestion`, `4_researcher`, `5_database`, `6_agents`, `7_frontend`, `8_enterprise` — each with **its own local state and its own `terraform.tfvars`** (copy from `terraform.tfvars.example`).
- Why (from `gameplan.md`): deploy guide by guide, avoid deploying later parts by accident, destroy each part independently, no state bucket to manage.
- Values pass between folders by hand (`terraform output` → paste into the next `tfvars` / `.env`), except `7_frontend`, which reads `5_database` and `6_agents` with `terraform_remote_state` (backend `local`).
- Missing `terraform.tfvars` = defaults are used = cryptic errors. It's one of the most common problems listed in Alex's `CLAUDE.md`.
- Destroy in reverse: 8 → 7 → 6 → 5 (biggest saving: Aurora) → 4 → 3 → 2.

## 7. Terraform + Docker (Week 3 Cyber)
```hcl
resource "docker_image" "app" {
  name = "${azurerm_container_registry.acr.login_server}/${var.project_name}:${var.docker_image_tag}"
  build {
    context    = "${path.module}/../.."
    dockerfile = "Dockerfile"
    platform   = "linux/amd64"
    no_cache   = true
  }
}
resource "docker_registry_image" "app" { name = docker_image.app.name }   # pushes it
```
⚠️ The Docker provider doesn't notice source code changes → `terraform taint docker_image.app` + `terraform taint docker_registry_image.app`, or apply with `-var="docker_image_tag=v2"`. Alex's researcher avoids the problem with a unique tag `deploy-<timestamp>`.

## 8. Troubleshooting map
| Symptom | Likely cause | Fix |
|---|---|---|
| `BucketAlreadyExists` | S3 names are global | add account ID / suffix |
| "Cannot create already existing endpoint" | interrupted apply, state lost | `terraform import` |
| Code change not deployed | hash/tag unchanged | `source_code_hash`, new tag, `taint` |
| Error acquiring the state lock | crashed run | `terraform force-unlock LOCK_ID` |
| Weird defaults / ARN not found (Alex) | no `terraform.tfvars` | copy example, fill values from earlier `terraform output` |
| `MissingSubscriptionRegistration` (Azure) | provider not registered | `az provider register --namespace Microsoft.App` |
| PowerShell breaks `-target=a.b` | quoting | `-target="a.b"` or `--%` |

## ✅ Recall check
1. What does `terraform plan` compare, and what do `+ ~ -` mean?
2. Why must you never commit `terraform.tfstate`?
3. What do the S3 bucket and DynamoDB table each do in remote state?
4. How does `count = cond ? 1 : 0` help?
5. Why does each Alex part have its own folder and state? One downside?
6. Your Docker code changed but Terraform says "No changes". Two fixes?
7. What is `terraform import` for?

<details><summary>Answers</summary>

1. Code (desired) vs state (current); create / change / destroy. 2. It may hold secrets and must stay unique — commits cause leaks and conflicts. 3. S3 stores the state file; DynamoDB holds the lock so only one run writes. 4. Turns a resource on/off by a variable. 5. Deploy/destroy each part independently, simple local state; downside: you copy outputs between folders by hand and state lives on one laptop. 6. `terraform taint` the image resources, or a new `docker_image_tag`. 7. Bring an existing real resource under Terraform's state.
</details>
