# ⭐ Deep dive · AWS IAM (Identity and Access Management)

> Every week of this course starts with "sign in as root, create a group, attach policies". Ed calls it "a very common chore". This page puts every IAM step from the course in one place, so the pattern sticks.
> 🎬 Video: [`prod_iam.mp4`](../assets/videos/prod_iam.mp4)

![IAM model](../assets/gifs/p02_iam_model.gif)

## Words decoded
| Term | English root → picture | Meaning in AWS |
|---|---|---|
| **Identity** | Latin *idem* "the same" → "the same person every time" | who you are (user, role) |
| **Principal** | Latin *princeps* "first, chief" → the main actor | the one making a request (user, role, service, `*`) |
| **Policy** | Greek *politeia* "rules of a city" | a JSON document of Allow/Deny rules |
| **Role** | an actor's *roll* of paper with their part → a costume/hat | an identity with no password; code **assumes** it to get temporary keys |
| **Assume** | Latin *assumere* "take up" → put on the hat | `sts:AssumeRole` = start acting as a role |
| **Trust policy** | "who I trust to wear my hat" | the role's list of principals allowed to assume it |
| **STS** | Security Token Service: a ticket office | hands out short-lived credentials |
| **ARN** | Amazon Resource Name: a full postal address | `arn:aws:lambda:us-east-1:123456789012:function:alex-planner` |
| **Federated** | Latin *foedus* "treaty" → an outside partner we have a treaty with | identities from outside AWS (GitHub OIDC) |
| **Least privilege** | the smallest key ring that still opens your doors | grant only the actions + resources needed |

## 1. The four building blocks (mnemonic **U-G-P-R**, mine)
| Block | Is it a person? | Course example |
|---|---|---|
| **User** | yes (has password / access keys) | `aiengineer` |
| **Group** | a box of users | `BroadAIEngineerAccess`, `TwinAccess`, `AlexAccess`, `AgentAccess` |
| **Policy** | rules (JSON) | `AWSLambda_FullAccess`, custom `AlexS3VectorsAccess` |
| **Role** | a hat for code/services | Lambda execution roles, `github-actions-twin-deploy` |

**Root user** = the account owner. Course rule: use root **only** for IAM setup and billing, protect it with **MFA**, and do everything else as `aiengineer`.

## 2. Anatomy of a policy
```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["sagemaker:InvokeEndpoint"],
    "Resource": "arn:aws:sagemaker:us-east-1:123456789012:endpoint/alex-embedding-endpoint"
  }]
}
```
**E-A-R** (mine): **E**ffect · **A**ction (`service:Verb`) · **R**esource (ARN, `*` = everything). Optional **Condition** (Week 2 OIDC, ECR repo policy).

*(General AWS knowledge, not from the course text)* How AWS decides: an explicit **Deny** always wins → otherwise any matching **Allow** permits → if nothing matches, it's denied by default.

## 3. Every group the course makes (cheat table)
| When | Group | Policies |
|---|---|---|
| W1 D5 | `BroadAIEngineerAccess` | `AWSLambda_FullAccess`, `AmazonEC2ContainerRegistryFullAccess`, `CloudWatchLogsFullAccess`, `IAMUserChangePassword`, `IAMFullAccess` |
| W2 D2 | `TwinAccess` | `AWSLambda_FullAccess`, `AmazonS3FullAccess`, `AmazonAPIGatewayAdministrator`, `CloudFrontFullAccess`, `IAMFullAccess`, `AmazonDynamoDBFullAccess_v2` (used later for the state lock) |
| W2 D3 | `TwinAccess` + | `AmazonBedrockFullAccess`, `CloudWatchFullAccess` |
| W3 D3 (Alex 1) | `AlexAccess` | `AmazonSageMakerFullAccess`, `AmazonBedrockFullAccess`, `CloudWatchEventsFullAccess`, custom **`AlexS3VectorsAccess`** (`s3vectors:*` — new service in 2025, no managed policy) |
| W4 D1 (Alex 5) | `AlexAccess` + | `AmazonRDSDataFullAccess`, `AWSLambda_FullAccess`, `AmazonSQSFullAccess`, `AmazonEventBridgeFullAccess`, `SecretsManagerReadWrite`, custom **`AlexRDSCustomPolicy`** (rds, rds-data, ec2 security groups, secretsmanager, kms) |
| Finale | `AgentAccess` | `AmazonBedrockFullAccess`, `AWSCodeBuildAdminAccess`, `BedrockAgentCoreFullAccess` |

Why `IAMFullAccess` for a developer? Because Lambda, Terraform and AgentCore **create roles** for your functions. *(General knowledge: in a real company this is too broad; a platform team usually limits it.)*

## 4. Two directions: identity policy vs resource policy ⭐
| Question | Policy type | Course examples |
|---|---|---|
| **"May I do this?"** | identity-based (attached to a user/role) | Lambda execution role → `bedrock:InvokeModel`, `s3:PutObject`, `rds-data:ExecuteStatement` |
| **"May you call me?"** | resource-based (attached to the thing) | `aws_lambda_permission` (API Gateway → Lambda), S3 **bucket policy** (`PublicReadGetObject`), **ECR repository policy** (`lambda.amazonaws.com` may pull images), Function URL permission `principal = "*"` |

### The execution role (the hat your Lambda wears)
```hcl
resource "aws_iam_role" "lambda_role" {
  assume_role_policy = jsonencode({            # TRUST policy: who may wear this hat
    Version = "2012-10-17"
    Statement = [{ Action = "sts:AssumeRole", Effect = "Allow",
                   Principal = { Service = "lambda.amazonaws.com" } }]
  })
}
resource "aws_iam_role_policy_attachment" "basic" {   # PERMISSIONS: what the hat allows
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"   # write logs
}
```
⚠️ AccessDenied **inside** a Lambda → fix the **execution role**, not your user (Week 2 Day 2 & 3: attach S3 and Bedrock to the role).

### Resource policy: let API Gateway call Lambda
```hcl
resource "aws_lambda_permission" "api_gw" {
  statement_id  = "AllowExecutionFromAPIGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.api.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.main.execution_arn}/*/*"
}
```

## 5. OIDC: GitHub Actions without stored keys ⭐⭐
![OIDC](../assets/gifs/p05_oidc_remote_state.gif)

Old way: an access key in GitHub secrets (long-lived, can leak). New way (GitHub recommends it):
```hcl
resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["1b511abead59c6ce207077c0bf0e0043b1382612"]
}

resource "aws_iam_role" "github_actions" {
  name = "github-actions-twin-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Action    = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = { "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com" }
        StringLike   = { "token.actions.githubusercontent.com:sub" = [
          "repo:${var.github_repository}:*",
          "repo:${owner}@*/${repo}@*:*"           # new sub format, repos after 15 Jul 2026
        ] }
      }
    }]
  })
}
```
Read it as a sentence: *"Anyone holding a token signed by GitHub, meant for AWS STS, coming from **my repo**, may wear this hat."*
- The role gets managed policies (Lambda, S3, API Gateway, CloudFront, Bedrock, DynamoDB, ACM, Route 53, `IAMReadOnlyAccess`) **plus** an inline policy for exactly the IAM actions Terraform needs (`iam:CreateRole`, `iam:PassRole`, `iam:AttachRolePolicy`, …).
- `iam:PassRole` = permission to hand a role to a service (e.g. give Lambda its execution role).
- Error **"Not authorized to perform sts:AssumeRoleWithWebIdentity"** → the `sub` in the trust policy doesn't match your repo.
- Provider already exists (one per account) → `terraform import aws_iam_openid_connect_provider.github arn:aws:iam::ACCOUNT:oidc-provider/token.actions.githubusercontent.com`.
- `-var="github_repository=username/digital-twin"` — **no** `https://`.

## 6. Least privilege in the Alex code (study these)
```hcl
# 3_ingestion: the ingest Lambda may only touch ONE endpoint and ONE vector bucket
{ Action = ["sagemaker:InvokeEndpoint"],
  Resource = "arn:aws:sagemaker:${region}:${account}:endpoint/${var.sagemaker_endpoint_name}" }
{ Action = ["s3vectors:PutVectors", "s3vectors:QueryVectors", "s3vectors:GetVectors", "s3vectors:DeleteVectors"],
  Resource = "arn:aws:s3vectors:${region}:${account}:bucket/${bucket}/index/*" }

# 6_agents: Planner may invoke only functions named alex-*
{ Action = ["lambda:InvokeFunction"], Resource = "arn:aws:lambda:${region}:${account}:function:alex-*" }

# 6_agents: Bedrock across regions (inference profiles route to several regions)
{ Action = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  Resource = ["arn:aws:bedrock:*::foundation-model/*", "arn:aws:bedrock:*:*:inference-profile/*"] }
```
- `us.amazon.nova-pro-v1:0` is an **inference profile**: one ID that may run in several US regions → the policy uses region `*`, and model access may be needed in more than one region (Alex `CLAUDE.md`).
- Aurora: `rds-data:*` on the cluster ARN + `secretsmanager:GetSecretValue` on the one secret ARN.

## 7. IAM propagation and other gotchas
- New roles take seconds to appear everywhere → `2_sagemaker` waits with `time_sleep` 15 s before creating the endpoint. "Invalid role" errors there are often propagation or quota, not real IAM problems.
- After adding a group/policy: **sign out and back in** (console).
- `aws sts get-caller-identity` = "who am I right now?" — the first debug command.
- Azure has **resource providers** to register, GCP has **APIs** to enable; AWS mostly needs only IAM permissions (Week 3 Day 1).

## ✅ Recall check
1. Name the 4 IAM building blocks and which ones are "people".
2. Your Lambda gets `AccessDeniedException` calling Bedrock. You are admin. Why?
3. Which policy lets API Gateway invoke a Lambda — identity or resource-based? What Terraform resource?
4. Read the OIDC trust policy aloud as one English sentence.
5. Why does the agents' Bedrock policy use region `*`?
6. Why did `2_sagemaker` add a 15-second sleep?
7. What does `iam:PassRole` allow?

<details><summary>Answers</summary>

1. Users, Groups (people/boxes of people), Policies (rules), Roles (hats). 2. The function runs as its execution role, which lacks Bedrock permissions. 3. Resource-based; `aws_lambda_permission`. 4. "Tokens signed by GitHub, for STS, from repo owner/repo, may assume this role." 5. Cross-region inference profiles can run the model in several regions. 6. IAM propagation delay before the endpoint uses the new role. 7. Handing an IAM role to an AWS service (e.g. creating a Lambda with an execution role).
</details>
