"""Credit tools: let an agent see prices, check credits and request a purchase.

Off by default, and to stay off on the directory-listed endpoint. Anthropic's
connector review criteria do not accept connectors that move money, and adding
tools to a listed server can send it back to review. Someone running the stdio
server, or a separate endpoint, opts in with AI_RETE_RAG_ENABLE_CREDITS=1.

No tool here can pay. `buy_credits` returns a page where the human does.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping

from mcp.server.mcpserver import MCPServer

ENABLE_VAR = "AI_RETE_RAG_ENABLE_CREDITS"
Requester = Callable[..., Awaitable[str]]

_READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}
_BUY = {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True,
        "openWorldHint": False}


def register_if_enabled(mcp: MCPServer, request: Requester, env: Mapping[str, str]) -> bool:
    enabled = env.get(ENABLE_VAR, "").strip().lower() in ("1", "true", "yes")
    if enabled:
        register(mcp, request)
    return enabled


def register(mcp: MCPServer, request: Requester) -> None:
    @mcp.tool(title="Get credit pricing", annotations=_READ_ONLY)
    async def get_pricing() -> str:
        """List the prepaid credit packs on sale. One credit pays for one
        decision after the plan's monthly quota is used up, and lasts `credits_last_months`
        months from payment. `amount` is in the
        currency's smallest unit (paise, cents). No account needed."""
        return await request("GET", "/credits/pricing")

    @mcp.tool(title="Check credit balance", annotations=_READ_ONLY)
    async def check_balance() -> str:
        """Show this account's credit balance, the next credits to expire, its monthly spending cap, how much
        of the cap is used or awaiting payment, and recent purchases with their
        status (open, paid, refunded, expired, failed)."""
        return await request("GET", "/credits")

    @mcp.tool(title="Request a credit purchase", annotations=_BUY)
    async def buy_credits(pack_id: str, idempotency_key: str) -> str:
        """Create a payment page for one credit pack. This charges nothing: the
        account holder opens `payment_url` and pays there, and credits arrive
        once the payment is confirmed. The link lasts 24 hours. Refused when it
        would pass the account's monthly spending cap, which only the account
        holder can change, on the website.

        Args:
            pack_id: The `id` of a pack on sale.
            idempotency_key: A unique ID for this purchase, 8 to 100 characters.
                Repeating it returns the same purchase instead of a second one.
        """
        return await request("POST", "/credits/purchases",
                             json={"pack_id": pack_id, "idempotency_key": idempotency_key})
