"""
Structured output: use response_format or tool schemas to get back typed JSON.
Eliminates brittle string parsing — the model is constrained to a valid schema.
"""

import json
import os
from pydantic import BaseModel, Field
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


class BugReport(BaseModel):
    title: str = Field(description="Short title of the bug")
    severity: str = Field(description="One of: LOW, MEDIUM, HIGH, CRITICAL")
    affected_component: str = Field(description="Which module or service is affected")
    suggested_fix: str = Field(description="One-sentence suggested fix")
    reproduction_steps: list[str] = Field(description="Steps to reproduce the issue")


def extract_bug_report(raw_description: str) -> BugReport:
    """Parse a free-text bug description into a structured BugReport."""
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Extract a structured bug report from the description provided.",
            },
            {"role": "user", "content": raw_description},
        ],
        response_format=BugReport,
        temperature=0.0,
    )
    return response.choices[0].message.parsed


if __name__ == "__main__":
    description = """
    Hey team, we're seeing a critical issue in production. When a user places an order
    and the payment service is slow (> 5 seconds), the order service times out and throws
    a 500. But the payment actually goes through — so the user gets charged but sees an
    error page. The order ends up in a zombie state. This has happened 3 times today.
    To reproduce: go to checkout, set network throttle to slow 3G, place order with
    a credit card. The payment processes but the order confirmation page never loads.
    """

    report = extract_bug_report(description)

    print("Parsed Bug Report:")
    print(json.dumps(report.model_dump(), indent=2))
    print(f"\nSeverity: {report.severity}")
    print(f"Component: {report.affected_component}")
