"""
Zero-shot prompting: give the task directly with no examples.
Best when the instruction is unambiguous and the model knows the format.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def zero_shot(task: str) -> str:
    """Send a single-turn zero-shot prompt and return the response text."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": task},
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    # Example 1: Sentiment classification
    text = "The deployment went smoothly and the team celebrated with coffee."
    result = zero_shot(f"Classify the sentiment of this text as POSITIVE, NEGATIVE, or NEUTRAL:\n\n{text}")
    print(f"Sentiment: {result}")

    # Example 2: Translate
    result = zero_shot("Translate 'The server is down' into German.")
    print(f"Translation: {result}")

    # Example 3: Summarise
    article = (
        "Apache Kafka is a distributed event streaming platform. "
        "It was originally developed at LinkedIn and open-sourced in 2011. "
        "Kafka handles trillions of events per day at large companies. "
        "It is widely used for real-time data pipelines and streaming analytics."
    )
    result = zero_shot(f"Summarise this in one sentence:\n\n{article}")
    print(f"Summary: {result}")
