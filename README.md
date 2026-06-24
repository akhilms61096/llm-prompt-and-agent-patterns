# llm-prompt-and-agent-patterns

A practical reference covering **prompt engineering techniques** and **agentic AI patterns** using Python and the OpenAI SDK — no heavy frameworks required.

Built as a learning guide after attending Microsoft's Agentic AI Design Patterns workshop and SAP's GenAI hands-on sessions.

## What's Covered

```
llm-prompt-and-agent-patterns/
├── 01_prompt_basics/         — Zero-shot, few-shot, chain-of-thought, structured outputs
├── 02_tool_use_agent/        — Function calling, the agent loop (Reason → Act → Observe)
└── 03_agentic_patterns/      — Single agent, sequential pipeline, reflection (maker-checker)
```

## Quick Reference

| Pattern | File | When to Use |
|---------|------|------------|
| Zero-shot | `01_prompt_basics/zero_shot.py` | Simple tasks with clear instructions |
| Few-shot | `01_prompt_basics/few_shot.py` | When examples help calibrate the output format |
| Chain-of-thought | `01_prompt_basics/chain_of_thought.py` | Multi-step reasoning problems |
| Structured output | `01_prompt_basics/structured_output.py` | When you need JSON/typed responses |
| Tool use agent | `02_tool_use_agent/tool_agent.py` | When the LLM needs to call external functions |
| Single agent | `03_agentic_patterns/single_agent.py` | Autonomous task completion with multiple tools |
| Sequential | `03_agentic_patterns/sequential.py` | Pipeline: each stage refines the previous output |
| Reflection | `03_agentic_patterns/reflection.py` | Maker-checker: one agent drafts, another critiques |

## Tech Stack

- **Python 3.11+**
- **OpenAI SDK** — Chat Completions API with function calling
- **Pydantic** — Structured output validation

## Setup

```bash
git clone https://github.com/akhilms61096/llm-prompt-and-agent-patterns.git
cd llm-prompt-and-agent-patterns

python -m venv .venv
source .venv/bin/activate   # macOS/Linux

pip install openai pydantic python-dotenv

cp .env.example .env
# Add your OPENAI_API_KEY (or any OpenAI-compatible key)
```

## Running Examples

```bash
# Prompt basics
python 01_prompt_basics/zero_shot.py
python 01_prompt_basics/chain_of_thought.py

# Tool use agent — classify and extract with tool calls
python 02_tool_use_agent/tool_agent.py

# Agentic patterns
python 03_agentic_patterns/single_agent.py
python 03_agentic_patterns/sequential.py
python 03_agentic_patterns/reflection.py
```

## Key Concepts

- **Zero-shot**: Give the task directly — no examples. Works well when instructions are unambiguous.
- **Few-shot**: Prefix your prompt with 2–5 input/output examples. Guides tone, format, and style.
- **Chain-of-thought**: Ask the model to "think step by step" before giving the final answer. Improves accuracy on math and multi-hop reasoning.
- **Structured output**: Use `response_format` or tool schemas to get back validated JSON instead of free text.
- **Agent loop**: The fundamental Reason → Act → Observe cycle. The LLM decides which tool to call; your code executes it; the result is fed back.
- **Sequential pattern**: A pipeline where Agent A produces output, Agent B refines it, Agent C validates it. Good for ETL-style workflows.
- **Reflection (maker-checker)**: One agent writes a draft; a second agent critiques and suggests improvements. Raises output quality without human review.

## References

- [Building Effective Agents — Anthropic](https://www.anthropic.com/research/building-effective-agents)
- [AI Agent Design Patterns — Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns)
- [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)
- [Prompt Engineering Guide — OpenAI](https://platform.openai.com/docs/guides/prompt-engineering)
