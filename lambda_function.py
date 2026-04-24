import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple


LOGGER = logging.getLogger()
LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO"))


RESTAURANT_DATA: List[Dict[str, Any]] = [
    {
        "name": "Saffron Table",
        "city": "Bengaluru",
        "cuisine": "Indian",
        "rating": 4.7,
        "price_range": "Premium",
    },
    {
        "name": "Olive & Oak Bistro",
        "city": "Mumbai",
        "cuisine": "Continental",
        "rating": 4.8,
        "price_range": "Premium",
    },
    {
        "name": "Spice Route Grill",
        "city": "Delhi",
        "cuisine": "Indian",
        "rating": 4.5,
        "price_range": "Mid-range",
    },
    {
        "name": "Bluefin Sushi Bar",
        "city": "Bengaluru",
        "cuisine": "Japanese",
        "rating": 4.6,
        "price_range": "Premium",
    },
    {
        "name": "Garden Terrace Cafe",
        "city": "Hyderabad",
        "cuisine": "Cafe",
        "rating": 4.4,
        "price_range": "Budget-friendly",
    },
]


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    request_id = getattr(context, "aws_request_id", str(uuid.uuid4()))
    request_timestamp = datetime.now(timezone.utc).isoformat()

    try:
        payload = parse_request_body(event)
        task = payload["task"].strip()
        log_event(
            level="INFO",
            message="Received task request",
            request_id=request_id,
            details={"task": task},
        )

        result = process_task(task)
        response_body = {
            "status": "success",
            "request_id": request_id,
            "timestamp": request_timestamp,
            "result": result["summary"],
            "metadata": result["metadata"],
        }
        log_event(
            level="INFO",
            message="Task processed successfully",
            request_id=request_id,
            details={"result_type": result["metadata"]["task_type"]},
        )
        return build_response(200, response_body)

    except ValueError as exc:
        log_event(
            level="WARNING",
            message="Validation error",
            request_id=request_id,
            details={"error": str(exc)},
        )
        return build_response(
            400,
            {
                "status": "error",
                "request_id": request_id,
                "message": str(exc),
            },
        )
    except Exception as exc:  # pragma: no cover - runtime safety
        log_event(
            level="ERROR",
            message="Unhandled exception while processing task",
            request_id=request_id,
            details={"error": str(exc)},
        )
        return build_response(
            500,
            {
                "status": "error",
                "request_id": request_id,
                "message": "Internal server error",
            },
        )


def parse_request_body(event: Dict[str, Any]) -> Dict[str, Any]:
    body = event.get("body")

    if body is None:
        raise ValueError("Request body is required.")

    if event.get("isBase64Encoded"):
        raise ValueError("Base64-encoded payloads are not supported by this sample.")

    if isinstance(body, str):
        try:
            payload = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError("Request body must be valid JSON.") from exc
    elif isinstance(body, dict):
        payload = body
    else:
        raise ValueError("Request body format is invalid.")

    task = payload.get("task")
    if not task or not isinstance(task, str):
        raise ValueError("The 'task' field must be a non-empty string.")

    return payload


def process_task(task: str) -> Dict[str, Any]:
    normalized_task = task.lower()

    if "restaurant" in normalized_task:
        suggestions = suggest_restaurants(task)
        return {
            "summary": format_restaurant_result(suggestions),
            "metadata": {
                "task_type": "restaurant_suggestion",
                "items_returned": len(suggestions),
            },
        }

    if "summarize" in normalized_task:
        return {
            "summary": (
                "This serverless processor detected a summarization request. "
                "For production, connect this flow to an LLM or document-processing service."
            ),
            "metadata": {
                "task_type": "summary_request",
                "items_returned": 1,
            },
        }

    return {
        "summary": (
            "Task accepted and classified successfully. "
            "No specialized workflow matched the request, so the generic execution path was used."
        ),
        "metadata": {
            "task_type": "generic",
            "items_returned": 1,
        },
    }


def suggest_restaurants(task: str) -> List[Dict[str, Any]]:
    city, cuisine = infer_preferences(task)
    suggestions = []

    for restaurant in RESTAURANT_DATA:
        if city and restaurant["city"].lower() != city:
            continue
        if cuisine and restaurant["cuisine"].lower() != cuisine:
            continue
        suggestions.append(restaurant)

    if not suggestions:
        suggestions = sorted(RESTAURANT_DATA, key=lambda item: item["rating"], reverse=True)[:3]
    else:
        suggestions = sorted(suggestions, key=lambda item: item["rating"], reverse=True)[:3]

    return suggestions


def infer_preferences(task: str) -> Tuple[str, str]:
    lowered = task.lower()
    cities = ["bengaluru", "mumbai", "delhi", "hyderabad"]
    cuisines = ["indian", "japanese", "continental", "cafe"]

    city = next((item for item in cities if item in lowered), "")
    cuisine = next((item for item in cuisines if item in lowered), "")
    return city, cuisine


def format_restaurant_result(suggestions: List[Dict[str, Any]]) -> str:
    parts = []
    for restaurant in suggestions:
        parts.append(
            f"{restaurant['name']} in {restaurant['city']} "
            f"({restaurant['cuisine']}, rating {restaurant['rating']}, {restaurant['price_range']})"
        )
    return "Top restaurant suggestions: " + "; ".join(parts)


def build_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }


def log_event(level: str, message: str, request_id: str, details: Dict[str, Any]) -> None:
    log_payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "message": message,
        "request_id": request_id,
        "details": details,
    }

    getattr(LOGGER, level.lower())(json.dumps(log_payload))
