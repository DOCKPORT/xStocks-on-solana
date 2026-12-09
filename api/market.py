"""Market endpoint for xStocks on Solana.

Answers one route: ``GET /api/market``. The route reads the prices through
``modules.market_reader`` and returns them as JSON, keyed by ticker.

The provider returns one row per tracked ticker in a single CoinGecko call, so
the endpoint takes no arguments. A ticker the provider does not cover is absent
from the map, and the browser draws a dash for it.

Prices travel as text, because a Decimal prints as ``4E-8`` for a small value
and the browser formatter rejects that shape.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Final

# The project root holds the modules package. Vercel bundles the project, and
# the local server imports this file directly, so the root is added once here.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.market_reader import MarketError, get_market_data

CACHE_SECONDS: Final[int] = 60


def market_payload() -> dict[str, Any]:
    """Return the price of every covered ticker as a JSON-ready map.

    Raises:
        MarketError: When the key is missing or the provider fails.
    """
    rows = get_market_data()

    prices: dict[str, dict[str, Any]] = {}
    for ticker, row in rows.items():
        if row is None:
            continue
        prices[ticker] = {
            "price": format(row.price_usd, "f"),
            "change_24h": (
                None if row.change_24h_percent is None else format(row.change_24h_percent, "f")
            ),
        }

    return {
        "fetched_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
        "prices": prices,
    }


def handle_get(path: str) -> tuple[int, dict[str, Any]]:
    """Answer one market request. Return a status code and a body."""
    try:
        return 200, market_payload()
    except MarketError as error:
        return 502, {"error": str(error)}


class handler(BaseHTTPRequestHandler):
    """Vercel entrypoint for GET /api/market."""

    def do_GET(self) -> None:
        status, body = handle_get(self.path)
        # Compact JSON keeps the price map small, because a read carries every
        # covered ticker.
        encoded = json.dumps(body, separators=(",", ":")).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", f"public, max-age={CACHE_SECONDS}")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)
