"""The credit tools: opt-in only, and within the same description policy."""
from __future__ import annotations

import asyncio
import re

import pytest
from mcp.server.mcpserver import MCPServer

from ai_rete_rag_mcp import credits, server
from test_tool_descriptions import DIRECTIVE_PATTERNS

NAMES = {"get_pricing", "check_balance", "buy_credits"}


def build(env):
    calls = []

    async def request(method, path, **kwargs):
        calls.append((method, path, kwargs))
        return "{}"
    mcp = MCPServer("t")
    return mcp, calls, credits.register_if_enabled(mcp, request, env)


def tools(mcp):
    return {t.name: t for t in asyncio.run(mcp.list_tools())}


def test_the_default_server_has_no_credit_tools():
    assert not NAMES & set(tools(server.mcp))


@pytest.mark.parametrize("value", ["", "0", "false"])
def test_stays_off(value):
    mcp, _, enabled = build({credits.ENABLE_VAR: value})
    assert not enabled and not tools(mcp)


def test_each_tool_calls_its_endpoint():
    mcp, calls, enabled = build({credits.ENABLE_VAR: "1"})
    assert enabled and set(tools(mcp)) == NAMES

    async def run():
        await mcp.call_tool("get_pricing", {})
        await mcp.call_tool("check_balance", {})
        await mcp.call_tool("buy_credits", {"pack_id": "small", "idempotency_key": "order-0001"})
    asyncio.run(run())
    assert calls == [
        ("GET", "/credits/pricing", {}), ("GET", "/credits", {}),
        ("POST", "/credits/purchases",
         {"json": {"pack_id": "small", "idempotency_key": "order-0001"}})]


def test_descriptions_follow_the_directory_policy():
    mcp, _, _ = build({credits.ENABLE_VAR: "true"})
    for name, tool in tools(mcp).items():
        assert tool.title
        assert not [p for p in DIRECTIVE_PATTERNS if re.search(p, tool.description, re.IGNORECASE)]
        assert not [n for n in NAMES - {name} if n in tool.description]
        hints = tool.annotations.model_dump(by_alias=True)
        assert all(isinstance(hints[h], bool)
                   for h in ("readOnlyHint", "destructiveHint", "openWorldHint"))
