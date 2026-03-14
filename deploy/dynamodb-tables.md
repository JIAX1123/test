# DynamoDB Table Schema

This app uses two DynamoDB tables for the first persistent storage version.

## Profiles table

- Table name: your choice, for example `job-applier-agent-profiles`
- Partition key: `profile_id` (`String`)

Stored item shape:

```json
{
  "profile_id": "abc123def456",
  "profile": {
    "...": "ResumeProfile payload"
  }
}
```

## Runs table

- Table name: your choice, for example `job-applier-agent-runs`
- Partition key: `run_id` (`String`)

Stored item shape:

```json
{
  "run_id": "abc123def456",
  "run": {
    "...": "RunRecord payload including logs"
  }
}
```

## Create with AWS CLI

Profiles table:

```bash
aws dynamodb create-table \
  --table-name job-applier-agent-profiles \
  --attribute-definitions AttributeName=profile_id,AttributeType=S \
  --key-schema AttributeName=profile_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```

Runs table:

```bash
aws dynamodb create-table \
  --table-name job-applier-agent-runs \
  --attribute-definitions AttributeName=run_id,AttributeType=S \
  --key-schema AttributeName=run_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```

## Required ECS environment variables

- `APP_STORE_BACKEND=dynamodb`
- `APP_DYNAMODB_PROFILES_TABLE=job-applier-agent-profiles`
- `APP_DYNAMODB_RUNS_TABLE=job-applier-agent-runs`

Optional:

- `APP_DYNAMODB_ENDPOINT_URL` for local testing against DynamoDB Local
- `AWS_REGION`
