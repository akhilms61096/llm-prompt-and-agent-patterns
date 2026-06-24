"""
Few-shot prompting: prefix the prompt with 2-5 labelled examples.
Guides the model on format, tone, and edge-case handling without fine-tuning.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Examples that show the model exactly the format we want
FEW_SHOT_EXAMPLES = [
    {"input": "NullPointerException at line 42", "label": "BUG"},
    {"input": "Add dark mode toggle to settings page", "label": "FEATURE"},
    {"input": "Update README with new API endpoints", "label": "DOCS"},
    {"input": "Login button unresponsive on mobile Safari", "label": "BUG"},
    {"input": "Increase default timeout from 30s to 60s", "label": "CONFIG"},
]


def build_few_shot_prompt(new_input: str) -> str:
    """Build a few-shot prompt from the example list plus the new input."""
    lines = ["Classify each issue as BUG, FEATURE, DOCS, or CONFIG.\n"]
    for ex in FEW_SHOT_EXAMPLES:
        lines.append(f'Input: "{ex["input"]}"')
        lines.append(f'Label: {ex["label"]}\n')
    lines.append(f'Input: "{new_input}"')
    lines.append("Label:")
    return "\n".join(lines)


def classify_issue(issue: str) -> str:
    """Classify a software issue using few-shot prompting."""
    prompt = build_few_shot_prompt(issue)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=10,
    )
    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    test_issues = [
        "Kafka consumer lag exceeds threshold — alerts firing",
        "Add CSV export to the reports screen",
        "Document the new /metrics endpoint",
        "Change log level from DEBUG to INFO in production",
    ]

    for issue in test_issues:
        label = classify_issue(issue)
        print(f'"{issue}" → {label}')
