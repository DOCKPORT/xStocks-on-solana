"""Wallet endpoint for xStocks on Solana.

Answers one route: ``GET /api/wallet?address=<base58>``. The route reads the
holdings through ``modules.wallet_reader`` and returns them as JSON. Nothing is stored.

The word ``demo``, in any case, reads the demo wallet instead. The address
comes from ``DEMO_WALLET_ADDRESS``, then from the untracked
``modules/demo_wallet.py``. The answer carries ``demo: true``, so the page can
name the demo. When no source holds an address, the route answers 503.

The numbers travel as strings, because a multiplier carries sixteen digits and
a JSON number would lose the tail.

Two entrypoints share one function: ``handle_get`` serves the local development
server, and the ``handler`` class is what Vercel calls.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from decimal import Decimal
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Final
from urllib.parse import parse_qs, urlparse

# The project root holds the modules package. Vercel bundles the project, and
# the local server imports this file directly, so the root is added once here.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.tickers import ASSETS  # noqa: E402
from modules.wallet_reader import (  # noqa: E402
    WalletError,
    get_holdings,
    is_valid_address,
)

CACHE_SECONDS: Final[int] = 30
DEMO_ALIAS: Final[str] = "demo"
DEMO_ENV_VAR: Final[str] = "DEMO_WALLET_ADDRESS"


def _demo_from_file() -> str:
    """Return the demo wallet from the untracked module, or an empty string.

    The file holds one raw string and stays out of git, the same way
    ``modules/market_key.py`` carries the CoinGecko key.
    """
    try:
        from modules.demo_wallet import DEMO_WALLET_ADDRESS  # type: ignore[import-not-found]
    except ImportError:
        return ""

    return DEMO_WALLET_ADDRESS.strip() if isinstance(DEMO_WALLET_ADDRESS, str) else ""


def _demo_address() -> str:
    """Return the demo wallet, preferring the environment value."""
    override = os.environ.get(DEMO_ENV_VAR, "").strip()
    return override or _demo_from_file()


def _resolve_alias(address: str) -> tuple[str, bool]:
    """Map the demo word to the demo address.

    Returns:
        The address to read and a flag that reports a demo read. A normal
        address returns unchanged with False.
    """
    if address.casefold() == DEMO_ALIAS:
        return _demo_address(), True
    return address, False


def _plain(value: Decimal) -> str:
    """Render a decimal without an exponent.

    A tiny balance turns into text like ``4E-8`` if the value is printed as is,
    and the browser formatter would reject it. The ``f`` style writes the digits
    out in full instead, so 4 base units at 8 decimals reads as 0.00000004.
    """
    return format(value, "f")


def wallet_payload(address: str, *, demo: bool = False) -> dict[str, Any]:
    """Return the holdings of one address as a JSON-ready map.

    Args:
        address: The wallet to read.
        demo: True when the request named the demo wallet.

    Raises:
        WalletError: When the address is unusable or the RPC call fails.
    """
    holdings = get_holdings(address)
    return {
        "address": address.strip(),
        "demo": demo,
        "fetched_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
        "tracked": len(ASSETS),
        "count": len(holdings),
        "holdings": [
            {
                "ticker": holding.ticker,
                "mint": holding.mint,
                "decimals": holding.decimals,
                "raw_amount": str(holding.raw_amount),
                "amount": _plain(holding.tokens),
                "multiplied": _plain(holding.multiplied_tokens),
                "multiplier": _plain(holding.multiplier),
            }
            for holding in holdings
        ],
    }


def handle_get(path: str) -> tuple[int, dict[str, Any]]:
    """Answer one wallet request. Return a status code and a body."""
    query = parse_qs(urlparse(path).query)
    address = (query.get("address") or [""])[0].strip()

    if not address:
        return 400, {"error": "no address given"}

    resolved, demo = _resolve_alias(address)
    if demo and not resolved:
        return 503, {"error": "the demo wallet is not configured"}
    if not is_valid_address(resolved):
        return 400, {"error": f"not a Solana address: {resolved}"}

    try:
        return 200, wallet_payload(resolved, demo=demo)
    except WalletError as error:
        return 502, {"error": str(error)}


class handler(BaseHTTPRequestHandler):
    """Vercel entrypoint for GET /api/wallet."""

    def do_GET(self) -> None:  # noqa: N802 - the base class fixes the name
        status, body = handle_get(self.path)
        encoded = json.dumps(body).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        # A wallet read names one address, so it must stay out of a shared
        # cache. The browser may reuse it for the cache window.
        self.send_header("Cache-Control", f"private, max-age={CACHE_SECONDS}")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)
