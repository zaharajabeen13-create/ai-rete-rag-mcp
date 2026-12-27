# ai·rete·rag MCP Server

<!-- mcp-name: com.ai-rete-rag/ai-rete-rag-mcp -->

Use [ai·rete·rag](https://ai-rete-rag.com) — deterministic rule-based decisions with
RAG-powered explanations — from Claude Code, Claude Desktop, or any MCP client.

The verdict always comes from the Rete rule engine (auditable, reproducible);
the LLM only explains *why*, grounded in your ingested policy documents.

## Tools

| Tool | What it does |
|---|---|
| `decide` | Make a decision in a domain — structured facts and/or free text, with optional Pattern 01 (rules scope retrieval) and Pattern 02 (retrieval into working memory). `as_of` reads the policy documents in force on an earlier day |
| `get_parameters` | The facts a domain's rules decide on (from your account's own rules), most decisive first — what to collect before `decide` |
| `list_rules` | Inspect a domain's rules — conditions, verdicts, salience, overlaps |
| `get_rule_source` | Fetch a domain's rule set as editable YAML |
| `import_policy_rules` | Turn a written policy document into draft rules, each citing the sentence it encodes (nothing is saved — review, then `put_rules`) |
| `put_rules` | Create or replace a domain's rule set from YAML (dry_run to validate) |
| `ingest_text` | Add policy text to a domain's knowledge base, optionally dated (`effective_from`, `effective_until`) or replacing an earlier version (`supersedes`) |
| `list_documents` | Browse a domain's ingested documents |
| `delete_domain` | Delete your own copy of a domain (rules and documents) to free a slot in your plan's domain limit; decision audits are kept |
| `get_usage` | Check your plan and remaining monthly decision quota |
| `get_decision` | Fetch a saved decision by its `decision_id`: facts, firings with citations, the exact rules it ran on, and whether they changed since (needs an API key) |
| `get_decision_reasons` | The rule-stated reasons behind a saved decision's unfavourable verdict, with each rule's citation and the facts that met it, plus a draft statement for review |

## Prompt: `decide_case`

An agent workflow for deciding a case in any domain on your account, including
your own: it calls `get_parameters` to learn which facts the rules decide on,
reads the case — text, photos, document scans, voice notes or video (the agent
reads the media itself; the API only receives the facts) — maps it onto those
exact fields, calls `decide` with `fact_sources` recording which file each fact
came from (kept in the decision's audit trail), and — while the result's
`missing_parameters` is non-empty (facts that could still change the verdict)
— asks you for them, most decisive first, and decides again. The verdict always
comes from the rules.

## Connect by URL (no install)

The server is also hosted, which is the only route for clients that connect to a
URL and have no field for a static header — claude.ai and Claude Desktop custom
connectors, in particular.

| URL | Auth | Reaches |
|---|---|---|
| `https://ai-rete-rag.com/mcp/auth` | Sign in with Google, once, in the browser | Your account — your domains, your plan quota |
| `https://ai-rete-rag.com/mcp` | None, or `Authorization: Bearer ik_...` | Shared demo domains anonymously; your account with a key |

Add `https://ai-rete-rag.com/mcp/auth` as a custom connector and approve the
prompt. Connections are listed under **Settings → Connected apps**, and
disconnecting one takes effect immediately.

## Claude plugins

This repo is also a Claude Code plugin marketplace. Each plugin bundles a skill
and connects the hosted server above (`/mcp/auth`, sign in once).

```
/plugin marketplace add zaharajabeen13-create/ai-rete-rag-mcp
/plugin install wcag-audit-rete@ai-rete-rag
```

| Plugin | What it does |
|---|---|
| [`wcag-audit-rete`](plugins/wcag-audit-rete) | Audits web pages and their audio/video against all WCAG 2.2 success criteria; the rule engine issues every pass/fail |

[`directory/wcag-audit-rete`](directory/wcag-audit-rete) is the same audit
without helper scripts, as submitted to the Claude directory. It is generated
from the plugin's source; don't edit it by hand.

## Install

No install needed with [uv](https://docs.astral.sh/uv/) — `uvx ai-rete-rag-mcp`
fetches and runs the server on demand (see the config snippets below).

Alternatively, install it as a package:

```bash
pip install ai-rete-rag-mcp         # from PyPI
pip install .                       # or from source, in this repo
```

## Configure

First create an API key: sign in at [ai-rete-rag.com](https://ai-rete-rag.com),
open **Settings → API Keys**, and create a key (`ik_...` — shown once).

### Claude Code

```bash
claude mcp add ai-rete-rag -e AI_RETE_RAG_API_KEY=ik_your-key-here -- uvx ai-rete-rag-mcp
```

(If you installed via pip, use `-- ai-rete-rag-mcp` instead of `-- uvx ai-rete-rag-mcp`.)

Or skip the install entirely and point it at the hosted endpoint with your key:

```bash
claude mcp add --transport http ai-rete-rag https://ai-rete-rag.com/mcp \
  --header "Authorization: Bearer ik_your-key-here"
```

### Claude Desktop / other clients (JSON)

```json
{
  "mcpServers": {
    "ai-rete-rag": {
      "command": "uvx",
      "args": ["ai-rete-rag-mcp"],
      "env": {
        "AI_RETE_RAG_API_KEY": "ik_your-key-here"
      }
    }
  }
}
```

(With a pip install, set `"command": "ai-rete-rag-mcp"` and drop `"args"`.)

Environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `AI_RETE_RAG_API_KEY` | *(none)* | Your API key — authenticates calls and ties them to your plan quota |
| `AI_RETE_RAG_API_URL` | `https://ai-rete-rag.com` | API base URL — point at `http://localhost:8000` for local dev |

Without a key you can still explore the shared demo domains (`fraud`,
`clinical`, `ecommerce`, …) subject to free-tier limits.

## Example

> "Use ai·rete·rag to decide whether this card transaction should be flagged:
> $4,200, the sixth transaction in the last hour, from a new device."

Claude calls `decide(domain="fraud", facts={...})` and returns the rule-derived
verdict plus a plain-English explanation citing the fraud policy.

Rules that decide credit or housing eligibility (loans, mortgages, credit
scoring, tenant screening) are not supported; the server refuses them.

<!-- mcp-name: com.ai-rete-rag/ai-rete-rag-mcp -->

## Credit tools (opt-in)

Set `AI_RETE_RAG_ENABLE_CREDITS=1` to add `get_pricing`, `check_balance` and
`buy_credits`. They are off by default. `buy_credits` never charges anything: it
returns a page where the account holder pays.
