"""get_decision / get_decision_reasons: read a saved decision through the MCP.

Both wrap existing REST routes (GET /decisions/{id} and
/decisions/{id}/adverse-action), so these tests pin the request each makes,
the id check that keeps a caller's value from reaching another route, and the
clear refusal when there is no API key (anonymous decisions are never saved).
"""
import asyncio

import pytest

from ai_rete_rag_mcp import server as srv

DECISION_ID = "f7ccae4c-5cb7-4474-90c0-981d7de36e33"


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def seen(monkeypatch):
    calls = {}

    async def fake_request(method, path, **kwargs):
        calls.update(method=method, path=path, **kwargs)
        return '{"ok": true}'
    monkeypatch.setattr(srv, "_request", fake_request)
    monkeypatch.setattr(srv, "API_KEY", "ik_test")
    return calls


@pytest.mark.anyio
async def test_get_decision_reads_the_saved_record(seen):
    assert await srv.get_decision(DECISION_ID) == '{"ok": true}'
    assert seen == {"method": "GET", "path": f"/decisions/{DECISION_ID}"}


@pytest.mark.anyio
async def test_get_decision_reasons_uses_the_default_verdicts(seen):
    assert await srv.get_decision_reasons(DECISION_ID) == '{"ok": true}'
    assert seen == {"method": "GET", "path": f"/decisions/{DECISION_ID}/adverse-action",
                    "params": None}


@pytest.mark.anyio
async def test_get_decision_reasons_passes_custom_verdicts(seen):
    await srv.get_decision_reasons(DECISION_ID, adverse_verdicts=["ESCALATE", " BLOCK "])
    assert seen["params"] == {"adverse_verdicts": "ESCALATE,BLOCK"}


@pytest.mark.anyio
@pytest.mark.parametrize("bad", ["", "../domains/fraud", "a/b", "x" * 65, "id?admin=1"])
async def test_an_id_that_is_not_a_decision_id_never_reaches_the_api(seen, bad):
    with pytest.raises(srv.ToolError, match="decision_id"):
        await srv.get_decision(bad)
    with pytest.raises(srv.ToolError, match="decision_id"):
        await srv.get_decision_reasons(bad)
    assert seen == {}


@pytest.mark.anyio
async def test_without_a_key_both_tools_explain_how_to_add_one(seen, monkeypatch):
    monkeypatch.setattr(srv, "API_KEY", "")
    monkeypatch.setattr(srv, "USER_ID", "")
    for call in (srv.get_decision(DECISION_ID), srv.get_decision_reasons(DECISION_ID)):
        with pytest.raises(srv.ToolError) as exc:
            await call
        assert "AI_RETE_RAG_API_KEY" in str(exc.value)
    assert seen == {}


@pytest.mark.anyio
async def test_a_request_key_is_enough(seen, monkeypatch):
    # Over HTTP the key belongs to the request, not the process.
    monkeypatch.setattr(srv, "API_KEY", "")
    monkeypatch.setattr(srv, "USER_ID", "")
    token = srv._request_api_key.set("ik_remote")
    try:
        await srv.get_decision(DECISION_ID)
    finally:
        srv._request_api_key.reset(token)
    assert seen["path"] == f"/decisions/{DECISION_ID}"


@pytest.mark.parametrize("name", ["get_decision", "get_decision_reasons"])
def test_is_annotated_read_only(name):
    tool = next(t for t in asyncio.run(srv.mcp.list_tools()) if t.name == name)
    ann = tool.annotations.model_dump(by_alias=True)
    assert ann["readOnlyHint"] is True
    assert ann["destructiveHint"] is False
