"""server.py and remote.py edges: legacy identity headers, API errors and
non-JSON bodies, optional decide fields, the thin forwarding tools, cached
token rejections and the console entry points."""
import json
from unittest.mock import MagicMock, patch

import httpx
import pytest

from ai_rete_rag_mcp import remote, server as srv


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def api(monkeypatch):
    """Answer the API from `state['handler']`, recording requests."""
    state = {"handler": lambda req: httpx.Response(200, json={}), "requests": []}

    def handler(req):
        state["requests"].append(req)
        return state["handler"](req)

    real = httpx.AsyncClient
    monkeypatch.setattr(srv.httpx, "AsyncClient",
                        lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    monkeypatch.setattr(srv, "API_KEY", "")
    return state


def test_legacy_identity_headers(monkeypatch):
    monkeypatch.setattr(srv, "API_KEY", "")
    monkeypatch.setattr(srv, "USER_ID", "u1")
    monkeypatch.setattr(srv, "USER_EMAIL", "u@x.com")
    headers = srv._headers()
    assert headers["X-User-Id"] == "u1" and headers["X-User-Email"] == "u@x.com"


@pytest.mark.anyio
class TestRequest:
    async def test_error_with_a_non_json_body(self, api):
        api["handler"] = lambda req: httpx.Response(502, text="Bad gateway")
        with pytest.raises(srv.ToolError, match="returned 502: Bad gateway"):
            await srv._request("GET", "/usage")

    async def test_non_json_success_body_is_returned_as_text(self, api):
        api["handler"] = lambda req: httpx.Response(200, text="plain")
        assert await srv._request("GET", "/live") == "plain"

    async def test_decide_sends_every_optional_field(self, api):
        await srv.decide("fraud", "q", facts={"a": 1}, unstructured_text="t",
                         filter_retrieval_with_rules=True, extract_from_retrieval=True,
                         fact_sources={"a": "x.pdf"})
        body = json.loads(api["requests"][0].content)
        assert body["unstructured_text"] == "t" and body["fact_sources"] == {"a": "x.pdf"}
        assert body["filter_retrieval_with_rules"] is True and body["extract_from_retrieval"] is True

    @pytest.mark.parametrize("call,method,path", [
        (lambda: srv.list_rules(), "GET", "/api/v1/rules"),
        (lambda: srv.list_rules("fraud"), "GET", "/api/v1/rules"),
        (lambda: srv.get_parameters("fraud"), "GET", "/api/v1/domains/fraud/parameters"),
        (lambda: srv.put_rules("acme", "[]", dry_run=True), "PUT", "/api/v1/domains/acme/rules"),
        (lambda: srv.import_policy_rules("acme", "Must pay."), "POST", "/api/v1/domains/acme/rules/import"),
    ])
    async def test_forwarding_tools(self, api, call, method, path):
        await call()
        req = api["requests"][0]
        assert (req.method, req.url.path) == (method, path)


def test_stdio_main_runs_the_server():
    with patch.object(srv.mcp, "run") as run:
        srv.main()
    run.assert_called_once()


def test_remote_main_serves_with_uvicorn(monkeypatch):
    fake = MagicMock()
    monkeypatch.setitem(__import__("sys").modules, "uvicorn", fake)
    monkeypatch.setenv("MCP_REMOTE_PORT", "9999")
    remote.main()
    assert fake.run.call_args.kwargs == {"host": "127.0.0.1", "port": 9999}


@pytest.mark.anyio
async def test_a_rejected_token_is_answered_from_cache(monkeypatch):
    calls = []

    def handler(req):
        calls.append(req)
        return httpx.Response(401)

    real = httpx.AsyncClient
    monkeypatch.setattr(remote.httpx, "AsyncClient",
                        lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    remote._TOKEN_CACHE.clear()
    assert await remote._token_is_valid("mk_bad") is False
    assert await remote._token_is_valid("mk_bad") is False
    assert len(calls) == 1
    remote._TOKEN_CACHE.clear()


def test_decide_case_prompt_names_the_domain_and_case():
    text = srv.decide_case("fraud", "Card used 6 times in an hour")
    assert "`fraud`" in text and "Card used 6 times in an hour" in text
