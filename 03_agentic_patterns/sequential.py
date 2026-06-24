"""
Sequential (pipeline) pattern: Agent A → Agent B → Agent C.

Each stage takes the previous stage's output as its input.
Good for ETL-style workflows where each step refines or transforms the data.

This example: Analyst → Technical Writer → Reviewer
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def call_llm(system_prompt: str, user_input: str) -> str:
    """Simple single-turn LLM call."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content


def run_pipeline(raw_incident: str) -> dict[str, str]:
    """
    Run a 3-stage sequential pipeline for incident post-mortem generation.

    Stage 1 — Analyst: Extract structured facts from the raw incident.
    Stage 2 — Writer:  Turn structured facts into a readable post-mortem.
    Stage 3 — Reviewer: Add action items and executive summary.
    """
    print("Stage 1: Analyst — extracting facts...")
    analysis = call_llm(
        system_prompt=(
            "You are an incident analyst. Extract key facts from the incident report: "
            "timeline, root cause, affected services, and impact. Output as structured bullet points."
        ),
        user_input=raw_incident,
    )

    print("Stage 2: Writer — drafting post-mortem...")
    draft = call_llm(
        system_prompt=(
            "You are a technical writer. Take the structured analysis and write a clear, "
            "professional post-mortem report with sections: Summary, Timeline, Root Cause, "
            "Impact, and Resolution."
        ),
        user_input=analysis,
    )

    print("Stage 3: Reviewer — adding action items...")
    final = call_llm(
        system_prompt=(
            "You are an engineering manager reviewing a post-mortem. "
            "Add an 'Action Items' section with 3–5 concrete prevention measures. "
            "Then prepend a 2-sentence 'Executive Summary' at the top."
        ),
        user_input=draft,
    )

    return {"analysis": analysis, "draft": draft, "final": final}


if __name__ == "__main__":
    incident = """
    At 14:32 UTC the payment-service started returning 503 errors.
    The on-call engineer was paged at 14:35. Investigation showed the DB connection
    pool was exhausted — all 50 connections were held by slow queries caused by a
    missing index on the transactions table after the 14:20 deployment.
    The deployment added a new filter on the transactions endpoint but the migration
    forgot to add the index. The engineer added the index manually at 15:05 and
    services recovered by 15:08. Total downtime: 36 minutes. ~1,200 failed checkouts.
    """

    results = run_pipeline(incident)

    print("\n" + "=" * 60)
    print("FINAL POST-MORTEM:")
    print("=" * 60)
    print(results["final"])
