# Prompt Basics

Four core prompt engineering techniques — each in its own runnable file.

| File | Technique | Key Idea |
|------|-----------|----------|
| `zero_shot.py` | Zero-shot | Task only, no examples. Fast and works for clear instructions. |
| `few_shot.py` | Few-shot | 2–5 labelled examples guide format and edge cases. |
| `chain_of_thought.py` | Chain-of-thought | "Think step by step" before the final answer. Improves multi-hop reasoning. |
| `structured_output.py` | Structured output | Constrain output to a Pydantic schema — no string parsing needed. |

## When to use each

- **Zero-shot first**: If the result is good, stop here. No examples needed.
- **Few-shot when format matters**: Classification labels, JSON shape, writing tone.
- **Chain-of-thought for logic**: Math, debugging, cause-effect chains. Ask explicitly: "think step by step".
- **Structured output for integration**: When downstream code consumes the LLM output.
