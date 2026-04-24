# Sample API Request and Response

## Request

```http
POST /task
Content-Type: application/json

{
  "task": "Find a restaurant and suggest options"
}
```

## Successful Response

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

## Validation Error Response

```json
{
  "status": "error",
  "request_id": "9a01af5e-7f31-46d0-9442-c0cdde4acfa7",
  "message": "The 'task' field must be a non-empty string."
}
```
