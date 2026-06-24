# Agentic Patterns

Three patterns that compose single agents into more capable systems.

## Patterns

### Single Agent (`single_agent.py`)
One agent with a rich tool set handles an entire task autonomously.

```
User → [Agent: reason, call tools, reason, call tools...] → Final answer
```
Use when: A single context window is enough for the task.

---

### Sequential Pipeline (`sequential.py`)
Agents are chained: each stage's output becomes the next stage's input.

```
Raw input → [Analyst] → structured facts → [Writer] → draft → [Reviewer] → final
```
Use when: Tasks have distinct phases (extract → transform → validate).

---

### Reflection — Maker-Checker (`reflection.py`)
A Maker agent drafts, a Checker agent critiques, Maker revises. Repeats N rounds.

```
Task → [Maker] → draft → [Checker] → critique → [Maker] → revised → ... → final
```
Use when: Output quality matters and errors are costly (code reviews, security analysis).

## Choosing a pattern

| Task | Pattern |
|------|---------|
| Answer a question using tools | Single agent |
| Multi-stage document generation | Sequential |
| High-stakes output where correctness matters | Reflection |
| Multiple independent research subtasks | Concurrent (see references) |
| Routing between specialist agents | Handoff (see references) |
