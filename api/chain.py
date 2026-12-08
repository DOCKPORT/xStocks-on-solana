"""Chain endpoint for xStocks on Solana.

Answers one route: ``GET /api/chain``, with an optional ticker list::

    /api/chain
    /api/chain?tickers=NVDAx,SPYx

The route reads the mint accounts through ``modules.chain_reader`` and returns, per
ticker, the decimals, the total scaled supply and the multiplier state. The
browser multiplies the scaled supply by the market price to show a market cap.

Supply travels as text, because a Decimal prints as ``4E-8`` for a small value
and the browser formatter rejects that shape.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Final
from urllib.parse import parse_qs, urlparse

# The project root holds the modules package. Vercel bundles the project, and
# the local server imports this file directly, so the root is added once here.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.chain_reader import ChainError, get_chain_data  # noqa: E402
from modules.tickers import ASSETS  # noqa: E402

CACHE_SECONDS: Final[int] = 30


def _wanted_mints(path: str) -> list[str] | None:
    """Return the mints named in the query, or None to mean every ticker.

    An unknown ticker is ignored, so one bad name never breaks a whole read.
    """
    query = parse_qs(urlparse(path).query)
    raw = (query.get("tickers") or [""])[0].strip()
    if not raw:
        return None

    mints: list[str] = []
    for name in raw.split(","):
        mint = ASSETS.get(name.strip())
        if mint is not None and mint not in mints:
            mints.append(mint)
    return mints


def chain_payload(path: str) -> dict[str, Any]:
    """Return the supply and multiplier state per ticker as a JSON-ready map.

    Raises:
        ChainError: When the RPC call fails.
    """
    mints = _wanted_mints(path)
    wanted = (
        ASSETS
        if mints is None
        else {ticker: mint for ticker, mint in ASSETS.items() if mint in mints}
    )
    by_mint = get_chain_data(list(wanted.values()))

    tickers: dict[str, dict[str, Any]] = {}
    for ticker, mint in wanted.items():
        row = by_mint.get(mint)
        if row is None:
            continue
        tickers[ticker] = {
            "decimals": row.decimals,
            "scaled_supply": format(row.scaled_supply, "f"),
            "multiplier": format(row.effective_multiplier, "f"),
            "pending_multiplier": format(row.pending_multiplier, "f"),
            "pending_at": (
                row.pending_effective_at.isoformat(timespec="seconds")
                if row.pending_scheduled and row.pending_effective_at is not None
                else None
            ),
        }

    return {
        "fetched_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
        "tracked": len(ASSETS),
        "count": len(tickers),
        "tickers": tickers,
    }


def handle_get(path: str) -> tuple[int, dict[str, Any]]:
    """Answer one chain request. Return a status code and a body."""
    try:
        return 200, chain_payload(path)
    except ChainError as error:
        return 502, {"error": str(error)}


class handler(BaseHTTPRequestHandler):
    """Vercel entrypoint for GET /api/chain."""

    def do_GET(self) -> None:  # noqa: N802 - the base class fixes the name
        status, body = handle_get(self.path)
        encoded = json.dumps(body).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", f"public, max-age={CACHE_SECONDS}")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)
