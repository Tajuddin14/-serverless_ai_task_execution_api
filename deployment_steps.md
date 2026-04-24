# Deployment Steps

These steps deploy the project using AWS Lambda, API Gateway HTTP API, and CloudWatch.

## 1. Prerequisites

- AWS account
- AWS CLI configured with `aws configure`
- Python 3.11 or later installed locally
- IAM permissions for Lambda, API Gateway, and CloudWatch Logs

## 2. Package the Lambda Function

From the project folder:

```bash
cd serverless_ai_task_execution_api
zip function.zip lambda_function.py
```

## 3. Create an IAM Role for Lambda

Create a trust policy file named `trust-policy.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Create the role:

```bash
aws iam create-role ^
  --role-name serverless-ai-task-lambda-role ^
  --assume-role-policy-document file://trust-policy.json
```

Attach the basic CloudWatch logging policy:

```bash
aws iam attach-role-policy ^
  --role-name serverless-ai-task-lambda-role ^
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
```

Wait around 10 to 20 seconds for IAM propagation.

## 4. Create the Lambda Function

Replace `<ACCOUNT_ID>` and `<REGION>`:

```bash
aws lambda create-function ^
  --function-name serverless-ai-task-api ^
  --runtime python3.11 ^
  --handler lambda_function.lambda_handler ^
  --zip-file fileb://function.zip ^
  --role arn:aws:iam::<ACCOUNT_ID>:role/serverless-ai-task-lambda-role ^
  --region <REGION>
```

## 5. Create the API Gateway HTTP API

```bash
aws apigatewayv2 create-api ^
  --name serverless-ai-task-http-api ^
  --protocol-type HTTP ^
  --target arn:aws:lambda:<REGION>:<ACCOUNT_ID>:function:serverless-ai-task-api ^
  --region <REGION>
```

This command returns an `ApiId` and the public `ApiEndpoint`.

## 6. Grant API Gateway Permission to Invoke Lambda

Replace `<API_ID>`, `<ACCOUNT_ID>`, and `<REGION>`:

```bash
aws lambda add-permission ^
  --function-name serverless-ai-task-api ^
  --statement-id apigateway-invoke-task ^
  --action lambda:InvokeFunction ^
  --principal apigateway.amazonaws.com ^
  --source-arn arn:aws:execute-api:<REGION>:<ACCOUNT_ID>:<API_ID>/*/*/task ^
  --region <REGION>
```

## 7. Create the `/task` Route

Get the API's integrations:

```bash
aws apigatewayv2 get-integrations ^
  --api-id <API_ID> ^
  --region <REGION>
```

Use the returned `IntegrationId`:

```bash
aws apigatewayv2 create-route ^
  --api-id <API_ID> ^
  --route-key "POST /task" ^
  --target integrations/<INTEGRATION_ID> ^
  --region <REGION>
```

## 8. Create the Default Stage

```bash
aws apigatewayv2 create-stage ^
  --api-id <API_ID> ^
  --stage-name '$default' ^
  --auto-deploy ^
  --region <REGION>
```

## 9. Test the Endpoint

Replace `<API_ENDPOINT>`:

```bash
curl -X POST <API_ENDPOINT>/task ^
  -H "Content-Type: application/json" ^
  -d "{\"task\":\"Find a restaurant and suggest options\"}"
```

## 10. Check CloudWatch Logs

Lambda automatically writes logs to CloudWatch under:

```text
/aws/lambda/serverless-ai-task-api
```

You can inspect them with:

```bash
aws logs tail /aws/lambda/serverless-ai-task-api --follow --region <REGION>
```
