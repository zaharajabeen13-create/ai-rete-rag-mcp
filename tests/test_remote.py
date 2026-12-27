"""
Tests for the remote (Streamable HTTP) transport.

The thing worth testing hardest is credential isolation: one process now serves
every caller, so a key that outlived its request would hand one user's account
to the next one through. The rest checks the endpoint really speaks MCP and
that anonymous discovery still works.
"""
from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from ai_rete_rag_mcp import remote as rm
from ai_rete_rag_mcp import server as srv
from ai_rete_rag_mcp.remote import app

MCP_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}


@pytest.fixture(scope="module")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="module")
async def client():
    """One app with its lifespan running, shared by the module.

    Two constraints force this shape. httpx's ASGITransport does not run
    lifespan events, and the MCP session manager starts its task group there —
    without it every call fails with "Task group is not initialized". And that
    manager refuses a second `.run()`, so the lifespan is entered once here
    rather than per test. Production runs the same way: one app, one lifespan,
    under uvicorn.
    """
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost"
        ) as c:
            yield c


def _parse(response: httpx.Response) -> dict:
    """Streamable HTTP replies as JSON or as a single SSE `data:` frame."""
    if response.headers.get("content-type", "").startswith("text/event-stream"):
        for line in response.text.splitlines():
            if line.startswith("data:"):
                return json.loads(line.removeprefix("data:").strip())
        raise AssertionError(f"no data frame in SSE response: {response.text!r}")
    return response.json()


async def _initialize(client: httpx.AsyncClient, headers: dict | None = None) -> httpx.Response:
    return await client.post("/mcp", headers={**MCP_HEADERS, **(headers or {})}, json={
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test", "version": "0"},
        },
    })


async def _call_tool(client: httpx.AsyncClient, name: str,
                     arguments: dict | None = None, headers: dict | None = None) -> dict:
    r = await client.post("/mcp", headers={**MCP_HEADERS, **(headers or {})}, json={
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": name, "arguments": arguments or {}},
    })
    return _parse(r)


class TestEndpointBasics:
    @pytest.mark.anyio
    async def test_health_reports_transport(self, client):
        r = await client.get("/mcp/health")
        assert r.status_code == 200
        assert r.json()["transport"] == "streamable-http"

    @pytest.mark.anyio
    async def test_health_lives_under_the_routed_prefix(self, client):
        # nginx and the Cloudflare Worker route `/mcp*`. A health check outside
        # that prefix is unreachable from the internet however well it works
        # locally — which is exactly how it shipped the first time.
        assert (await client.get("/mcp/health")).status_code == 200
        assert (await client.get("/health")).status_code == 404

    @pytest.mark.anyio
    async def test_server_card_is_served_for_smithery(self, client):
        # Smithery falls back to this when scanning for tools doesn't succeed.
        r = await client.get("/.well-known/mcp/server-card.json")
        assert r.status_code == 200
        card = r.json()
        assert card["name"] == "com.ai-rete-rag/ai-rete-rag-mcp"
        assert card["remotes"][0]["type"] == "streamable-http"

    @pytest.mark.anyio
    async def test_initialize_handshake_succeeds(self, client):
        r = await _initialize(client)
        assert r.status_code == 200
        assert _parse(r)["result"]["serverInfo"]["name"] == "ai-rete-rag"

    @pytest.mark.anyio
    async def test_all_twelve_tools_are_exposed(self, client):
        # The remote transport must expose exactly what stdio does — same
        # definitions, different door.
        await _initialize(client)
        r = await client.post("/mcp", headers=MCP_HEADERS, json={
            "jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {},
        })
        assert {t["name"] for t in _parse(r)["result"]["tools"]} == {
            "decide", "list_rules", "get_rule_source", "import_policy_rules",
            "put_rules", "ingest_text", "list_documents", "get_usage", "get_parameters",
            "delete_domain", "get_decision", "get_decision_reasons",
        }


class TestTransportSecurityMatchesProduction:
    """The DNS-rebinding settings, checked against the names traffic arrives on.

    Both of these shipped broken because the module was tested at a layer where
    the header under test is whatever the test client happened to send. Assert
    the real values instead.
    """

    @pytest.mark.anyio
    async def test_the_host_the_worker_forwards_is_allowed(self, client):
        # The Cloudflare Worker rewrites the hostname to api.ai-rete-rag.com
        # before forwarding, so that — not the public apex — is the Host this
        # app sees in production. Omitting it 421'd every request on the URL
        # that goes into three directory listings.
        r = await _initialize(client, {"Host": "api.ai-rete-rag.com"})
        assert r.status_code == 200

    @pytest.mark.anyio
    async def test_a_browser_origin_is_allowed(self, client):
        # `allowed_origins=["*"]` is not a wildcard in this SDK — it matches an
        # Origin header whose literal value is `*`. Every real browser origin
        # got a 403 while server-side callers, which send no Origin, passed.
        r = await _initialize(client, {"Origin": "https://claude.ai"})
        assert r.status_code == 200

    @pytest.mark.anyio
    async def test_an_unlisted_origin_is_still_rejected(self, client):
        r = await _initialize(client, {"Origin": "https://evil.example"})
        assert r.status_code == 403

    @pytest.mark.anyio
    async def test_preflight_is_answered(self, client):
        # The MCP app routes GET, POST and DELETE, so a preflight reached it and
        # got a 405 — and any request carrying Content-Type: application/json
        # triggers one. Allowing the origin was necessary and not sufficient.
        r = await client.options("/mcp", headers={
            "Origin": "https://glama.ai",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        })
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "https://glama.ai"

    @pytest.mark.anyio
    async def test_the_response_a_browser_reads_carries_the_cors_headers(self, client):
        # Without this header the browser blocks the response after the fact,
        # even where no preflight was needed.
        r = await _initialize(client, {"Origin": "https://glama.ai"})
        assert r.headers["access-control-allow-origin"] == "https://glama.ai"
        assert "mcp-session-id" in r.headers.get("access-control-expose-headers", "")

    @pytest.mark.anyio
    async def test_an_unlisted_origin_gets_no_cors_headers(self, client):
        r = await client.options("/mcp", headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
        })
        assert "access-control-allow-origin" not in r.headers


class TestCredentialIsolation:
    """One process, many callers. A key must not outlive its request."""

    @pytest.fixture
    def seen_keys(self, monkeypatch) -> list[str]:
        """Record the key each tool invocation actually resolved to."""
        recorded: list[str] = []

        async def fake_request(method: str, path: str, **kwargs):
            recorded.append(srv.current_api_key())
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        monkeypatch.setattr(srv, "API_KEY", "")
        return recorded

    @pytest.mark.anyio
    async def test_bearer_key_reaches_the_tool(self, client, seen_keys):
        await _initialize(client, {"Authorization": "Bearer ik_caller_one"})
        await _call_tool(client, "get_usage",
                         headers={"Authorization": "Bearer ik_caller_one"})
        assert seen_keys == ["ik_caller_one"]

    @pytest.mark.anyio
    async def test_key_does_not_leak_to_the_next_caller(self, client, seen_keys):
        # The failure this guards against is silent and severe: a caller with
        # no key of their own inheriting the previous caller's account.
        await _call_tool(client, "list_documents", {"domain": "fraud"},
                         headers={"Authorization": "Bearer ik_secret_one"})
        await _call_tool(client, "list_documents", {"domain": "fraud"})
        assert seen_keys == ["ik_secret_one", ""]

    @pytest.mark.anyio
    async def test_concurrent_callers_keep_separate_keys(self, client, monkeypatch):
        # ContextVars are the reason this holds. A module-level global would
        # pass this only by luck of scheduling, and fail under real load.
        observed: dict[str, str] = {}

        async def fake_request(method: str, path: str, **kwargs):
            key = srv.current_api_key()
            await asyncio.sleep(0.01)  # force interleaving between callers
            observed[key] = srv.current_api_key()
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        monkeypatch.setattr(srv, "API_KEY", "")

        await asyncio.gather(*(
            _call_tool(client, "list_documents", {"domain": "fraud"},
                       headers={"Authorization": f"Bearer ik_{tag}"})
            for tag in ("alpha", "beta", "gamma")
        ))
        # Each request saw its own key before and after the await point.
        assert observed == {f"ik_{t}": f"ik_{t}" for t in ("alpha", "beta", "gamma")}

    @pytest.mark.anyio
    async def test_unverified_identity_headers_cannot_be_set_remotely(
        self, client, monkeypatch
    ):
        # X-User-Id is an unverified claim the API honours in dev posture. It is
        # env-only by design; a remote caller must never be able to supply one.
        sent: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            sent.append(srv._headers())
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        monkeypatch.setattr(srv, "API_KEY", "")
        monkeypatch.setattr(srv, "USER_ID", "")
        monkeypatch.setattr(srv, "USER_EMAIL", "")

        await _call_tool(client, "list_documents", {"domain": "fraud"}, headers={
            "X-User-Id": "someone-elses-account",
            "X-User-Email": "victim@example.com",
        })
        # X-Forwarded-For is set from the accepted connection and belongs here;
        # the identity headers are the ones that must not survive the hop.
        assert "X-User-Id" not in sent[0]
        assert "X-User-Email" not in sent[0]
        assert "Authorization" not in sent[0]

    @pytest.mark.anyio
    async def test_non_bearer_authorization_is_ignored(self, client, seen_keys):
        await _call_tool(client, "list_documents", {"domain": "fraud"},
                         headers={"Authorization": "Basic dXNlcjpwYXNz"})
        assert seen_keys == [""]


class TestRateLimitAttribution:
    """The API rate-limits per client IP, and every call from this endpoint
    reaches it over loopback. Without forwarding the real caller, all remote
    users share one bucket and throttle each other."""

    @pytest.fixture
    def sent_headers(self, monkeypatch) -> list[dict]:
        captured: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            captured.append(srv._headers())
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        monkeypatch.setattr(srv, "API_KEY", "")
        return captured

    @pytest.mark.anyio
    async def test_caller_ip_is_forwarded(self, client, sent_headers):
        await _call_tool(client, "list_documents", {"domain": "fraud"})
        assert sent_headers[0].get("X-Forwarded-For")

    @pytest.mark.anyio
    async def test_caller_supplied_forwarded_for_is_not_trusted(self, client, sent_headers):
        # Otherwise anyone could pick an IP to dodge the limit, or wear
        # someone else's and exhaust their bucket.
        await _call_tool(client, "list_documents", {"domain": "fraud"},
                         headers={"X-Forwarded-For": "203.0.113.9"})
        assert sent_headers[0].get("X-Forwarded-For") != "203.0.113.9"

    @pytest.mark.anyio
    async def test_stdio_sends_no_forwarded_for(self, monkeypatch):
        # Over stdio the caller is the local machine; inventing an IP here
        # would attribute a local user's traffic to a made-up client.
        monkeypatch.setattr(srv, "API_KEY", "ik_local")
        assert "X-Forwarded-For" not in srv._headers()


class TestUsageChannel:
    """Calls are labelled for the API's identity-free day-level counts, so the
    hosted endpoint, local installs and the website can be told apart."""

    @pytest.mark.anyio
    async def test_hosted_endpoint_labels_calls_mcp_remote(self, client, monkeypatch):
        sent: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            sent.append(srv._headers())
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        await _call_tool(client, "list_documents", {"domain": "fraud"})
        assert sent[0]["X-Client-Channel"] == "mcp-remote"

    def test_stdio_server_alone_labels_calls_mcp_stdio(self):
        # A separate interpreter: importing remote (as this module does)
        # switches the label for the whole process, which is the point.
        import subprocess
        import sys
        out = subprocess.run(
            [sys.executable, "-c",
             "from ai_rete_rag_mcp import server; print(server._headers()['X-Client-Channel'])"],
            capture_output=True, text=True, check=True,
        )
        assert out.stdout.strip() == "mcp-stdio"


class TestAnonymousAccess:
    @pytest.mark.anyio
    async def test_no_key_still_lists_tools(self, client):
        # Demo domains work without a key, and the directories scan the
        # endpoint unauthenticated — discovery must not require credentials.
        await _initialize(client)
        r = await client.post("/mcp", headers=MCP_HEADERS, json={
            "jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {},
        })
        assert r.status_code == 200
        assert _parse(r)["result"]["tools"]

    @pytest.mark.anyio
    async def test_get_usage_without_a_key_explains_both_transports(self, monkeypatch):
        monkeypatch.setattr(srv, "API_KEY", "")
        monkeypatch.setattr(srv, "USER_ID", "")
        # Raised, not returned, so the client sees isError: true.
        with pytest.raises(srv.ToolError) as exc:
            await srv.get_usage()
        out = str(exc.value)
        assert "Authorization" in out and "AI_RETE_RAG_API_KEY" in out


class TestProtectedEndpoint:
    """/mcp/auth — the OAuth door, for clients that cannot send a static header.

    The split is the thing under test. If OAuth ever leaks onto /mcp, every
    anonymous caller — the demo, the directory scanners, Glama's in-browser
    try-it — meets a sign-in wall instead of a decision.
    """

    @pytest.fixture()
    def accepts_tokens(self, monkeypatch):
        """Treat any mk_ token as good, without reaching for the API."""
        async def _valid(token: str) -> bool:
            return token.startswith("mk_")
        monkeypatch.setattr(rm, "_token_is_valid", _valid)
        rm._TOKEN_CACHE.clear()

    @pytest.mark.anyio
    async def test_challenges_a_caller_with_no_token(self, client):
        r = await client.post("/mcp/auth", headers=MCP_HEADERS, json={
            "jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {},
        })
        assert r.status_code == 401
        # The resource_metadata parameter is what starts the flow — without it a
        # client has nowhere to discover registration and sign-in, and a 401 is
        # just a closed door.
        challenge = r.headers["www-authenticate"]
        assert challenge.startswith("Bearer ")
        assert "/.well-known/oauth-protected-resource/mcp/auth" in challenge

    @pytest.mark.anyio
    async def test_rejects_a_token_the_api_does_not_recognise(self, client, monkeypatch):
        async def _invalid(token: str) -> bool:
            return False
        monkeypatch.setattr(rm, "_token_is_valid", _invalid)
        rm._TOKEN_CACHE.clear()
        r = await client.post("/mcp/auth", headers={**MCP_HEADERS,
                                                    "Authorization": "Bearer mk_revoked"},
                              json={"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                    "params": {}})
        assert r.status_code == 401

    @pytest.mark.anyio
    async def test_a_valid_token_reaches_the_same_tools(self, client, accepts_tokens):
        # Same definitions, different door — server.py is not duplicated.
        auth = {"Authorization": "Bearer mk_good"}
        r = await client.post("/mcp/auth", headers={**MCP_HEADERS, **auth}, json={
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "test", "version": "0"}},
        })
        assert r.status_code == 200
        assert _parse(r)["result"]["serverInfo"]["name"] == "ai-rete-rag"

    @pytest.mark.anyio
    async def test_a_trailing_slash_is_still_the_protected_endpoint(self, client):
        # Mounting this as a Starlette route matched only *below* the prefix, so
        # the bare path fell through to the anonymous mount and 404'd — which a
        # client reads as "no such endpoint", never starting the OAuth flow.
        for path in ("/mcp/auth", "/mcp/auth/"):
            r = await client.post(path, headers=MCP_HEADERS, json={
                "jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {},
            })
            assert r.status_code == 401, path

    @pytest.mark.anyio
    async def test_resource_metadata_is_served_for_the_protected_path_only(self, client):
        r = await client.get("/.well-known/oauth-protected-resource/mcp/auth")
        assert r.status_code == 200
        body = r.json()
        assert body["resource"].endswith("/mcp/auth")
        assert body["authorization_servers"]

        # The same document must NOT exist for /mcp. That 404 is the signal that
        # the anonymous endpoint needs no sign-in.
        assert (await client.get("/.well-known/oauth-protected-resource/mcp")).status_code == 404

    @pytest.mark.anyio
    async def test_the_anonymous_endpoint_is_untouched(self, client):
        r = await _initialize(client)
        assert r.status_code == 200
        assert "www-authenticate" not in r.headers

    @pytest.mark.anyio
    async def test_a_revoked_token_stops_working_at_once(self, client, monkeypatch):
        """A success is never cached, so Disconnect takes effect on the next call.

        It used to be cached for 60s, which meant a revoked token kept passing
        this gate for up to a minute after the user pressed Disconnect — while
        Settings told them it was immediate. Revocation is the one answer that
        has to be fresh: it is the button someone reaches for when they believe
        a connection is compromised.
        """
        live = {"ok": True}
        calls = []

        class _Reply:
            def __init__(self, status_code): self.status_code = status_code

        async def _ask(self, url, **kwargs):
            calls.append(url)
            return _Reply(200 if live["ok"] else 401)

        monkeypatch.setattr(httpx.AsyncClient, "get", _ask)
        rm._TOKEN_CACHE.clear()

        auth = {"Authorization": "Bearer mk_live"}
        body = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "t", "version": "0"}}}

        assert (await client.post("/mcp/auth", headers={**MCP_HEADERS, **auth},
                                  json=body)).status_code == 200
        assert (await client.post("/mcp/auth", headers={**MCP_HEADERS, **auth},
                                  json=body)).status_code == 200
        # Every request asks — a second call must not be served from a cached yes.
        assert len(calls) == 2, f"expected one check per request, got {len(calls)}"

        live["ok"] = False   # the user pressed Disconnect
        assert (await client.post("/mcp/auth", headers={**MCP_HEADERS, **auth},
                                  json=body)).status_code == 401
        rm._TOKEN_CACHE.clear()

    @pytest.mark.anyio
    async def test_an_unreachable_api_fails_closed(self, client, monkeypatch):
        """A token we cannot verify is not a token we accept — answering
        otherwise would serve an anonymous session under an authenticated URL."""
        async def _boom(*_args, **_kwargs):
            raise httpx.ConnectError("no route")
        monkeypatch.setattr(httpx.AsyncClient, "get", _boom)
        rm._TOKEN_CACHE.clear()
        r = await client.post("/mcp/auth", headers={**MCP_HEADERS,
                                                    "Authorization": "Bearer mk_unknown"},
                              json={"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                    "params": {}})
        assert r.status_code == 401
        rm._TOKEN_CACHE.clear()


class TestFactSources:
    """The decide tool carries the agent's fact provenance through to the API,
    where it lands in the decision's audit record."""

    @pytest.mark.anyio
    async def test_fact_sources_reach_the_api(self, client, monkeypatch):
        sent: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            sent.append(kwargs.get("json") or {})
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        await _call_tool(client, "decide", {
            "domain": "fraud", "query": "approve?", "facts": {"amount_usd": 700},
            "fact_sources": {"amount_usd": "receipt.pdf"},
        })
        assert sent[0]["fact_sources"] == {"amount_usd": "receipt.pdf"}

    @pytest.mark.anyio
    async def test_omitted_when_not_given(self, client, monkeypatch):
        sent: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            sent.append(kwargs.get("json") or {})
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        await _call_tool(client, "decide", {"domain": "fraud", "query": "approve?"})
        assert "fact_sources" not in sent[0]


class TestDocumentValidity:
    """ingest_text carries document dates and supersession, and decide carries
    as_of, through to the API; each is omitted when not given."""

    @pytest.fixture
    def sent(self, monkeypatch):
        sent: list[dict] = []

        async def fake_request(method: str, path: str, **kwargs):
            sent.append(kwargs.get("json") or {})
            return "{}"

        monkeypatch.setattr(srv, "_request", fake_request)
        return sent

    @pytest.mark.anyio
    async def test_ingest_passes_dates_and_supersedes(self, client, sent):
        await _call_tool(client, "ingest_text", {
            "domain": "fraud", "text": "Velocity limit is 5 per hour", "source": "velocity-2026.txt",
            "effective_from": "2026-07-01", "supersedes": "velocity-2025.txt",
        })
        assert sent[0]["effective_from"] == "2026-07-01"
        assert sent[0]["supersedes"] == "velocity-2025.txt"
        assert "effective_until" not in sent[0]

    @pytest.mark.anyio
    async def test_ingest_without_dates_sends_none(self, client, sent):
        await _call_tool(client, "ingest_text", {"domain": "fraud", "text": "x"})
        assert set(sent[0]) == {"domain", "text", "metadata"}

    @pytest.mark.anyio
    async def test_decide_passes_as_of(self, client, sent):
        await _call_tool(client, "decide", {"domain": "fraud", "query": "q", "as_of": "2026-06-30"})
        assert sent[0]["as_of"] == "2026-06-30"
        await _call_tool(client, "decide", {"domain": "fraud", "query": "q"})
        assert "as_of" not in sent[1]


def _fake_api(monkeypatch, handler) -> None:
    """Route the server's own API calls to `handler`, leaving the test client
    (also an httpx.AsyncClient) untouched."""
    real = httpx.AsyncClient

    class _Client(real):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(srv.httpx, "AsyncClient", _Client)


class TestToolResultShape:
    """What Microsoft 365 Copilot receives (Teams validation ticket #5971696)."""

    @pytest.mark.anyio
    async def test_rule_source_is_sent_once_as_plain_text(self, client, monkeypatch):
        # With structured output on, the SDK also sent the reply as one escaped
        # string in structuredContent, which clients are told to prefer.
        async def fake_request(method: str, path: str, **kwargs):
            return json.dumps({"domain": "fraud", "rules_yaml": "- name: a\n",
                               "rules": [{}], "editable": False, "exists": True})
        monkeypatch.setattr(srv, "_request", fake_request)
        body = await _call_tool(client, "get_rule_source", {"domain": "fraud"})
        result = body["result"]
        assert "structuredContent" not in result
        assert result["content"][0]["text"].startswith("Complete rule set for domain `fraud`")
        assert result.get("isError") is False

    @pytest.mark.anyio
    async def test_rule_source_has_no_output_schema(self, client):
        r = await client.post("/mcp", headers=MCP_HEADERS, json={
            "jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
        tools = {t["name"]: t for t in _parse(r)["result"]["tools"]}
        assert "outputSchema" not in tools["get_rule_source"]

    @pytest.mark.anyio
    async def test_an_api_error_is_flagged_as_an_error(self, client, monkeypatch):
        # A refusal used to arrive as ordinary text with isError false, so a
        # client could not tell "sign in required" from data.
        _fake_api(monkeypatch, lambda req: httpx.Response(401, json={"detail": "Sign in required"}))
        body = await _call_tool(client, "list_documents", {"domain": "fraud"})
        result = body["result"]
        assert result["isError"] is True
        assert result["content"][0]["text"] == (
            "Error executing tool list_documents: ai·rete·rag API returned 401: Sign in required")

    @pytest.mark.anyio
    async def test_an_unreachable_api_is_flagged_as_an_error(self, client, monkeypatch):
        def unreachable(req):
            raise httpx.ConnectError("no route", request=req)
        _fake_api(monkeypatch, unreachable)
        body = await _call_tool(client, "list_documents", {"domain": "fraud"})
        assert body["result"]["isError"] is True
        assert "could not reach" in body["result"]["content"][0]["text"]
