"""
Tool-use agent: implements the fundamental Reason → Act → Observe loop.

The LLM decides which tool to call (if any). Your code executes the tool.
The result is fed back as a new message. This repeats until the LLM stops
calling tools and returns a final answer.
"""

import json
import os
import random
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ---------------------------------------------------------------------------
# Mock tools — in a real agent these would call real APIs/databases
# ---------------------------------------------------------------------------

def get_service_status(service_name: str) -> dict:
    """Return mock health status for a named microservice."""
    statuses = {
        "order-service": {"status": "HEALTHY", "latency_ms": 45, "error_rate": 0.001},
        "payment-service": {"status": "DEGRADED", "latency_ms": 320, "error_rate": 0.08},
        "inventory-service": {"status": "HEALTHY", "latency_ms": 30, "error_rate": 0.0},
        "notification-service": {"status": "DOWN", "latency_ms": None, "error_rate": 1.0},
    }
    return statuses.get(service_name, {"status": "UNKNOWN", "message": f"No data for '{service_name}'"})


def get_recent_errors(service_name: str, limit: int = 5) -> list[dict]:
    """Return mock recent error log entries for a service."""
    if service_name == "payment-service":
        return [
            {"timestamp": "2025-12-01T10:12:33Z", "level": "ERROR", "message": "Connection pool exhausted"},
            {"timestamp": "2025-12-01T10:11:55Z", "level": "ERROR", "message": "Timeout waiting for DB"},
            {"timestamp": "2025-12-01T10:10:01Z", "level": "WARN",  "message": "Response time exceeded SLA"},
        ][:limit]
    return [{"timestamp": datetime.utcnow().isoformat() + "Z", "level": "INFO", "message": "No recent errors"}]


def get_kafka_consumer_lag(topic: str, consumer_group: str) -> dict:
    """Return mock Kafka consumer lag for a topic/group."""
    lag = random.randint(0, 50000) if topic == "payment-events" else random.randint(0, 100)
    return {"topic": topic, "consumer_group": consumer_group, "lag": lag, "partitions": 12}


# ---------------------------------------------------------------------------
# Tool schema definitions (what the LLM sees)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_service_status",
            "description": "Get the current health status and metrics of a named microservice.",
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {"type": "string", "description": "Name of the service, e.g. 'payment-service'"}
                },
                "required": ["service_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recent_errors",
            "description": "Get recent error log entries for a service.",
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {"type": "string"},
                    "limit": {"type": "integer", "description": "Max entries to return (default 5)"},
                },
                "required": ["service_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_kafka_consumer_lag",
            "description": "Get Kafka consumer lag for a topic and consumer group.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "consumer_group": {"type": "string"},
                },
                "required": ["topic", "consumer_group"],
            },
        },
    },
]

TOOL_MAP = {
    "get_service_status": get_service_status,
    "get_recent_errors": get_recent_errors,
    "get_kafka_consumer_lag": get_kafka_consumer_lag,
}


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------

def run_agent(user_query: str, max_iterations: int = 10) -> str:
    """Run the Reason → Act → Observe loop until the LLM stops calling tools."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are an on-call SRE assistant. Use the available tools to investigate "
                "service health, diagnose issues, and summarise your findings clearly."
            ),
        },
        {"role": "user", "content": user_query},
    ]

    for i in range(max_iterations):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.0,
        )
        msg = response.choices[0].message

        # No more tool calls — final answer
        if not msg.tool_calls:
            return msg.content

        # Execute each tool call and append results
        messages.append(msg)
        for tc in msg.tool_calls:
            fn_name = tc.function.name
            fn_args = json.loads(tc.function.arguments)
            print(f"  [tool call] {fn_name}({fn_args})")

            result = TOOL_MAP[fn_name](**fn_args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    return "Max iterations reached without a final answer."


if __name__ == "__main__":
    query = (
        "We're seeing increased checkout failures. "
        "Can you check the order-service and payment-service health, "
        "look at any recent errors for payment-service, "
        "and check the Kafka lag for the payment-events topic in the checkout-group?"
    )
    print(f"Query: {query}\n")
    answer = run_agent(query)
    print(f"\nAgent Answer:\n{answer}")
