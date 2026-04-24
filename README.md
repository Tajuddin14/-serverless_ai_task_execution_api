# Serverless AI Task Execution API

Interview-ready AWS serverless project built with Python. It exposes a REST endpoint through API Gateway, executes task-processing logic in AWS Lambda, and logs every request to CloudWatch using structured JSON logs.

## Project Objective

Users send a JSON task request to an HTTP endpoint. API Gateway forwards the request to a Python Lambda function, the function processes the task, and the API returns a structured JSON response.

## Architecture

```mermaid
flowchart LR
    U["Client"] --> G["Amazon API Gateway<br/>POST /task"]
    G --> L["AWS Lambda<br/>Python handler"]
    L --> C["Amazon CloudWatch Logs"]
    L --> R["Structured JSON Response"]
```

## AWS Services Used

- Amazon API Gateway HTTP API
- AWS Lambda
- Amazon CloudWatch Logs
- IAM for Lambda execution permissions

## Features

- REST endpoint: `POST /task`
- Accepts JSON input with a `task` field
- Production-style Lambda proxy response format
- Structured JSON logging for observability
- Error handling for invalid input and server failures
- Simple AI-like task routing using rule-based processing
- Easy to extend with OpenAI or other LLM APIs later

## Files

```text
serverless_ai_task_execution_api/
├── README.md
├── deployment_steps.md
├── lambda_function.py
├── requirements.txt
└── sample_request_response.md
```

## Lambda Function Behavior

The Lambda function:

1. validates the incoming API Gateway request body
2. extracts the `task`
3. classifies the task using lightweight Python logic
4. returns structured JSON
5. writes structured logs to CloudWatch

For the sample input:

```json
{
  "task": "Find a restaurant and suggest options"
}
```

the Lambda returns top restaurant suggestions from a small in-memory dataset.

## How to Deploy

Use the step-by-step guide in [deployment_steps.md](/C:/Users/tajus/Documents/Codex/2026-04-24-you-are-a-senior-backend-engineer/serverless_ai_task_execution_api/deployment_steps.md).

The deployment flow is:

1. package the Lambda code
2. create the IAM role
3. create the Lambda function
4. create the API Gateway HTTP API
5. grant invoke permission to API Gateway
6. create the `POST /task` route
7. enable the default stage
8. test the endpoint

AWS documents Lambda proxy integrations and API Gateway routing here:
- [Lambda proxy integrations in API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/set-up-lambda-proxy-integrations.html)
- [Create integrations for HTTP APIs in API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations.html)
- [Tutorial: Create a REST API with a Lambda proxy integration](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-create-api-as-simple-proxy-for-lambda.html)

## API Usage

### Request

```bash
curl -X POST https://your-api-id.execute-api.your-region.amazonaws.com/task ^
  -H "Content-Type: application/json" ^
  -d "{\"task\":\"Find a restaurant and suggest options\"}"
```

### Response

```json
{
  "status": "success",
  "request_id": "9a01af5e-7f31-46d0-9442-c0cdde4acfa7",
  "timestamp": "2026-04-24T08:00:00.000000+00:00",
  "result": "Top restaurant suggestions: Olive & Oak Bistro in Mumbai (Continental, rating 4.8, Premium); Saffron Table in Bengaluru (Indian, rating 4.7, Premium); Bluefin Sushi Bar in Bengaluru (Japanese, rating 4.6, Premium)",
  "metadata": {
    "task_type": "restaurant_suggestion",
    "items_returned": 3
  }
}
```

More examples are in [sample_request_response.md](/C:/Users/tajus/Documents/Codex/2026-04-24-you-are-a-senior-backend-engineer/serverless_ai_task_execution_api/sample_request_response.md).

## CloudWatch Logging

Each invocation writes structured JSON logs containing:

- timestamp
- log level
- request id
- high-level event message
- task details or error details

This makes the function easier to debug in CloudWatch Logs Insights.

## Interview Value

This project demonstrates:

- serverless backend design on AWS
- API Gateway to Lambda integration
- production-style Python request handling
- structured logging and observability
- deployment thinking with IAM and CLI automation

## Future Improvements

- replace rule-based task execution with OpenAI or Amazon Bedrock
- add request authentication with API keys or JWT authorizers
- store request history in DynamoDB
- package with AWS SAM or Terraform for repeatable IaC deployments
