# Tool Use Agent

The fundamental building block of all agentic systems.

## The Agent Loop

```
User input
    ↓
LLM (Reason): "I need to call get_service_status"
    ↓
Your code (Act): calls the function
    ↓
LLM (Observe): receives the result, reasons again
    ↓
... repeats until LLM stops calling tools ...
    ↓
Final answer
```

## Files

- `tool_agent.py` — Complete agent loop with 3 mock SRE tools (service status, error logs, Kafka lag)

## Key implementation points

1. **Tool schemas** tell the LLM what functions are available and what arguments they take.
2. **`tool_choice="auto"`** lets the LLM decide whether to call a tool.
3. **Tool results** are returned as `role: tool` messages — they must include the `tool_call_id`.
4. The loop runs until `msg.tool_calls` is empty (final answer) or `max_iterations` is hit.
