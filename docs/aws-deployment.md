# AWS Deployment Guide

This project is a good fit for:

- Backend API: Amazon ECS on Fargate
- Backend image registry: Amazon ECR
- Frontend: AWS Amplify Hosting
- Secrets: AWS Secrets Manager
- Logs: Amazon CloudWatch

This repo now includes:

- Amplify build config: `amplify.yml`
- ECS task definition template: `deploy/ecs-task-definition.json`
- DynamoDB schema notes: `deploy/dynamodb-tables.md`
- a storage abstraction rooted at `app/store/`

## 1. Current production caveat

The backend currently stores profiles and application runs in process memory via `app/memory_store.py`.

That means:

- data disappears when the container restarts
- multiple backend tasks will not share state
- `nova_act` browser sessions are not practical for normal production use yet

For a first deployment, use production primarily for `dry_run` and resume parsing.

The app now selects its storage backend through `APP_STORE_BACKEND`.
Implemented backends:

- `memory`
- `dynamodb`

## 2. Backend container

The backend is containerized with the root `Dockerfile`.

Build locally:

```bash
docker build -t job-applier-agent-api .
docker run --rm -p 8000:8000 job-applier-agent-api
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## 3. Required backend environment variables

Optional but supported:

- `APP_STORE_BACKEND`
- `APP_DYNAMODB_PROFILES_TABLE`
- `APP_DYNAMODB_RUNS_TABLE`
- `APP_DYNAMODB_ENDPOINT_URL`
- `GROQ_API_KEY`
- `GROQ_MODEL`
- `NOVA_ACT_API_KEY`
- `CORS_ORIGINS`

Recommended production `CORS_ORIGINS` value:

```text
https://main.<your-amplify-domain>,https://<your-custom-frontend-domain>
```

## 4. Push the backend image to ECR

Create an ECR repository:

```bash
aws ecr create-repository --repository-name job-applier-agent-api
```

Authenticate Docker to ECR:

```bash
aws ecr get-login-password --region <aws-region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<aws-region>.amazonaws.com
```

Build and tag:

```bash
docker build -t job-applier-agent-api .
docker tag job-applier-agent-api:latest <account-id>.dkr.ecr.<aws-region>.amazonaws.com/job-applier-agent-api:latest
```

Push:

```bash
docker push <account-id>.dkr.ecr.<aws-region>.amazonaws.com/job-applier-agent-api:latest
```

## 5. Store secrets in Secrets Manager

Create secrets for the backend:

- `job-applier-agent/GROQ_API_KEY`
- `job-applier-agent/NOVA_ACT_API_KEY`

You can skip `NOVA_ACT_API_KEY` until you design a real remote-browser workflow.

## 6. Create DynamoDB tables

Use the schema in `deploy/dynamodb-tables.md`.

At minimum, create:

- one profiles table keyed by `profile_id`
- one runs table keyed by `run_id`

## 7. Deploy the backend on ECS Fargate

Create:

- ECS cluster
- task definition
- ECS service
- Application Load Balancer
- target group using `/health`

Task definition recommendations:

- launch type: Fargate
- cpu: `512`
- memory: `1024`
- container port: `8000`
- command: default from Dockerfile

Container environment:

- plain env:
  - `APP_STORE_BACKEND`
  - `APP_DYNAMODB_PROFILES_TABLE`
  - `APP_DYNAMODB_RUNS_TABLE`
  - `CORS_ORIGINS`
  - `GROQ_MODEL`
- secrets from Secrets Manager:
  - `GROQ_API_KEY`
  - `NOVA_ACT_API_KEY`

Service recommendations:

- desired count: `1` for initial deployment
- public ALB listener: `443`
- health check path: `/health`

The task role must also allow DynamoDB access to the two app tables.

Minimum IAM actions:

- `dynamodb:GetItem`
- `dynamodb:PutItem`

## 8. Deploy the frontend on Amplify

This frontend is a Vite app in `frontend/`.

Build command:

```bash
npm ci
npm run build
```

Output directory:

```text
dist
```

Set this environment variable in Amplify:

```text
VITE_API_BASE_URL=https://<your-backend-domain>
```

If you connect the Git repository directly to Amplify, set the app root to `frontend`.

This repo already includes an `amplify.yml` that uses that layout.

## 9. Recommended next production improvements

Before calling this production-ready, replace the in-memory backend state:

1. Move resume file blobs into S3 instead of only keeping extracted text.
2. Store uploaded resume files in S3.
3. Add authentication before exposing the API publicly.
4. Add structured application logs and request IDs.
5. Decide whether `nova_act` should be disabled in production or moved into a separate worker system.

## 10. Suggested first deployment sequence

1. Deploy backend on ECS with `dry_run` only.
2. Deploy frontend on Amplify and wire `VITE_API_BASE_URL`.
3. Confirm `/health`, resume parsing, and `/apply` in `dry_run`.
4. Confirm records persist across backend restarts using DynamoDB.
5. Revisit `nova_act` only after remote browser review is designed.
