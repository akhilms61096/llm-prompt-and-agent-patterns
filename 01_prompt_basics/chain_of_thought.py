"""
Chain-of-thought prompting: ask the model to reason step-by-step before the answer.
Significantly improves accuracy on multi-step logic, math, and debugging tasks.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def ask_with_cot(question: str) -> str:
    """Ask a question using chain-of-thought — model shows reasoning then answers."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful problem solver. "
                    "Always think through the problem step by step, "
                    "then give your final answer on a line starting with 'Answer:'"
                ),
            },
            {"role": "user", "content": question},
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content


def ask_direct(question: str) -> str:
    """Ask the same question without chain-of-thought for comparison."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant. Answer directly."},
            {"role": "user", "content": question},
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    # Multi-hop reasoning — CoT makes a noticeable difference
    questions = [
        (
            "A Kafka topic has 12 partitions. We have 3 consumer groups each reading it. "
            "Each consumer group has 5 consumers. How many consumers in each group are idle?"
        ),
        (
            "A microservice processes 1000 requests/sec. Each request creates 3 DB rows. "
            "The DB can handle 2000 writes/sec. After how many seconds will the DB be saturated "
            "if traffic doubles every 10 seconds starting now?"
        ),
    ]

    for q in questions:
        print("=" * 60)
        print(f"QUESTION: {q}\n")
        print("--- Direct answer ---")
        print(ask_direct(q))
        print("\n--- Chain-of-thought ---")
        print(ask_with_cot(q))
        print()
