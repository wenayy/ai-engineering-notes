# ⚡ AI in Production · command cheat sheet

## AWS identity & debugging
```bash
aws configure                                   # key, secret, region, json
aws sts get-caller-identity                     # who am I?
aws sts get-caller-identity --query Account --output text
aws logs tail /aws/lambda/<function> --follow   # live logs
aws lambda get-function-configuration --function-name alex-planner | grep LANGFUSE
```

## Docker → ECR → Lambda (Week 1)
```bash
aws ecr get-login-password --region $R | docker login --username AWS --password-stdin $ACC.dkr.ecr.$R.amazonaws.com
docker build --platform linux/amd64 --provenance=false -t app .
docker tag app:latest $ACC.dkr.ecr.$R.amazonaws.com/app:latest
docker push $ACC.dkr.ecr.$R.amazonaws.com/app:latest
aws lambda update-function-code --function-name consultation-app --image-uri $ACC.dkr.ecr.$R.amazonaws.com/app:latest --region $R
```

## S3 / CloudFront (Week 2)
```bash
aws s3 sync ./out s3://<frontend-bucket>/ --delete
aws s3 rm s3://<bucket> --recursive            # empty before destroy
aws cloudfront create-invalidation --distribution-id <ID> --paths "/*"
```

## Terraform
```bash
terraform init [-backend-config=key=value …]
terraform workspace new|select|show|list|delete <env>
terraform plan  -var="project_name=twin" -var="environment=dev"
terraform apply [-auto-approve] [-var-file=prod.tfvars] [-target=aws_ecr_repository.researcher]
terraform output [-raw api_gateway_url]
terraform destroy
terraform import <address> <real-id>
terraform taint docker_image.app
terraform force-unlock <LOCK_ID>
terraform state list ; terraform show
```

## Azure (Week 3 Day 1)
```bash
az login ; az account show
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights
az containerapp logs show --name cyber-analyzer --resource-group cyber-analyzer-rg --follow
az group delete --name cyber-analyzer-rg --yes
```

## GCP (Week 3 Day 2)
```bash
gcloud init ; gcloud projects list ; gcloud config set project $TF_VAR_project_id
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
gcloud auth application-default login
gcloud auth configure-docker
gcloud run services logs read cyber-analyzer --limit=50 --region=$REGION
gcloud run services proxy cyber-analyzer --region=us-central1
```

## Alex (Weeks 3–4) — always `uv run`, never `pip`/`python`
```bash
cd backend/ingest     && uv run package.py && uv run test_search_s3vectors.py "query"
cd backend/researcher && uv run deploy.py  && uv run test_research.py "topic"
cd backend/database   && uv run run_migrations.py && uv run seed_data.py && uv run verify_database.py
cd backend            && uv run package_docker.py && uv run deploy_all_lambdas.py && uv run test_full.py
cd backend            && uv run watch_agents.py --lookback 10
cd scripts            && uv run run_local.py   # local; uv run deploy.py → S3 + CloudFront
aws sagemaker describe-endpoint --endpoint-name alex-embedding-endpoint
aws rds describe-db-clusters --db-cluster-identifier alex-aurora-cluster --query 'DBClusters[0].EnableHttpEndpoint'
```

## AgentCore (Finale)
```bash
uv run agentcore configure -e looper.py --region us-west-2
uv run agentcore launch
uv run agentcore invoke '{"prompt": "..."}'
```

## Money safety checklist ✅
- [ ] Budgets $1 / $5 / $10 set, root has MFA
- [ ] Lambda reserved concurrency set; no provisioned concurrency
- [ ] CloudFront plan = Pay as you go
- [ ] Aurora destroyed when not working (`terraform/5_database`)
- [ ] Researcher scheduler off (`-var="scheduler_enabled=false"`)
- [ ] Azure + GCP `terraform destroy` after Week 3
- [ ] Resource Explorer / Tag Editor search for leftovers; Cost Explorer by service
