"""
Single agent with multiple tools: a self-contained agent that handles
a full task end-to-end using the tool loop from 02_tool_use_agent.

This extends the basic tool loop with a reusable Agent class and
a richer tool set — the foundation for all multi-agent patterns.
"""

import json
import os
from dataclasses import dataclass, field
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


# ---------------------------------------------------------------------------
# Mock tools
# ---------------------------------------------------------------------------

def search_knowledge_base(query: str) -> str:
    """Search internal KB articles. Returns relevant snippet."""
    kb = {
        "kafka lag": "High Kafka consumer lag usually means the consumer is slow or the topic throughput increased. Check JVM heap, network I/O, and partition count.",
        "db connection": "Connection pool exhaustion: increase pool size, check for connection leaks, or scale the DB. Use HikariCP metrics to identify bottlenecks.",
        "memory leak": "For JVM memory leaks: take a heap dump with `jmap -dump`, analyse in Eclipse MAT. Look for growing retained heap in repeated GC cycles.",
        "high latency": "P99 latency spikes: check thread pool saturation, GC pause times, and downstream service response times. Add distributed tracing.",
    }
    for keyword, advice in kb.items():
        if keyword in query.lower():
            return advice
    return "No matching KB article found."


def create_jira_ticket(title: str, description: str, priority: str = "MEDIUM") -> dict:
    """Create a mock JIRA ticket and return the ticket details."""
    ticket_id = f"OPS-{hash(title) % 10000:04d}"
    return {
        "ticket_id": ticket_id,
        "title": title,
        "priority": priority,
        "status": "OPEN",
        "url": f"https://jira.example.com/browse/{ticket_id}",
    }


def send_slack_alert(channel: str, message: str) -> dict:
    """Mock: send an alert to a Slack channel."""
    return {"sent": True, "channel": channel, "preview": message[:80]}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search internal knowledge base articles for troubleshooting guidance.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_jira_ticket",
            "description": "Create a JIRA ticket for tracking an issue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                },
                "required": ["title", "description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_slack_alert",
            "description": "Send an alert message to a Slack channel.",
            "parameters": {
                "type": "object",
                "properties": {
                    "channel": {"type": "string", "description": "Channel name, e.g. #incidents"},
                    "message": {"type": "string"},
                },
                "required": ["channel", "message"],
            },
        },
    },
]

TOOL_MAP = {
    "search_knowledge_base": search_knowledge_base,
    "create_jira_ticket": create_jira_ticket,
    "send_slack_alert": send_slack_alert,
}


# ---------------------------------------------------------------------------
# Reusable Agent class
# ---------------------------------------------------------------------------

@dataclass
class Agent:
    name: str
    system_prompt: str
    tools: list = field(default_factory=list)
    tool_map: dict = field(default_factory=dict)
    max_iterations: int = 15

    def run(self, user_input: str) -> str:
        """Run the agent loop and return the final answer."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_input},
        ]

        for _ in range(self.max_iterations):
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=self.tools or None,
                tool_choice="auto" if self.tools else None,
                temperature=0.0,
            )
            msg = response.choices[0].message

            if not msg.tool_calls:
                return msg.content

            messages.append(msg)
            for tc in msg.tool_calls:
                fn = tc.function.name
                args = json.loads(tc.function.arguments)
                print(f"  [{self.name}] {fn}({args})")
                result = self.tool_map[fn](**args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result),
                })

        return "Max iterations reached."


if __name__ == "__main__":
    ops_agent = Agent(
        name="ops-agent",
        system_prompt=(
            "You are an on-call operations agent. When given an incident description: "
            "1. Search the knowledge base for relevant guidance. "
            "2. Create a JIRA ticket to track the issue. "
            "3. Send a Slack alert to #incidents with a brief summary. "
            "4. Respond with a clear summary of what you found and what was created."
        ),
        tools=TOOLS,
        tool_map=TOOL_MAP,
    )

    incident = (
        "We have an alert firing: Kafka consumer lag for the payments topic has exceeded "
        "50,000 messages in the checkout consumer group. This started 10 minutes ago."
    )

    print(f"Incident: {incident}\n")
    result = ops_agent.run(incident)
    print(f"\nAgent Response:\n{result}")
