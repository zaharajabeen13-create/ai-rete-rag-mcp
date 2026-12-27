# ai-rete-rag-mcp 0.14.0

Brings the public package from 0.12.1 up to the version the hosted server runs.

- Two read-only tools, `get_decision` and `get_decision_reasons`, read a saved
  decision and the rule-stated reasons behind an unfavourable verdict.
- The `loan` demo is retired, and the server says that credit and housing
  eligibility rules are refused (0.13.0, not published separately).
- `decide` explains the `citation` on each rule firing.
- Opt-in credit tools, off unless `AI_RETE_RAG_ENABLE_CREDITS=1`.

## C4 Level 3: components

```mermaid
C4Component
  title ai-rete-rag-mcp 0.14.0
  Person(user, "Claude user")
  System_Ext(claude, "Claude (MCP client)")
  Container_Boundary(mcp, "ai_rete_rag_mcp (this repo)") {
    Component(tools, "Tool definitions", "server.py", "decide, rules, documents, usage, get_decision, get_decision_reasons")
    Component(credits, "Credit tools", "credits.py (opt-in)", "Registered only when enabled")
    Component(remote, "Hosted transport", "remote.py", "Same tools over HTTP")
  }
  System(api, "ai-rete-rag API", "FastAPI /api/v1")
  Rel(user, claude, "asks")
  Rel(claude, tools, "calls")
  Rel(remote, tools, "serves")
  Rel(tools, credits, "registers if enabled")
  Rel(tools, api, "HTTPS + Bearer key")
```

## SOLID

| Principle | How it applies |
|---|---|
| Single responsibility | `server.py` defines tools, `remote.py` only serves them over HTTP, `credits.py` only holds the opt-in credit tools. |
| Open/closed | New tools are added beside the others; existing tools keep their behaviour. |
| Interface segregation | `get_decision` and `get_decision_reasons` are separate, so a client that needs only the reasons doesn't fetch the whole record. |
| Dependency inversion | Every tool depends on `_request` and the REST contract, not on the backend's code. |

## Publish

From a clean checkout of `main`:

```bash
rm -rf dist
python -m build
twine check dist/*
twine upload dist/*
mcp-publisher publish
```

PyPI goes first, because the MCP registry entry points at the PyPI version.
Neither version number can be reused once published.
