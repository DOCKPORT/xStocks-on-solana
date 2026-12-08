#!/usr/bin/env python3
"""Market provider for Multipliers on Solana.

Reads price data for the supported xStocks from the CoinGecko RWA endpoints.
The ticker table in ``modules/tickers.py`` decides which rows survive: the
provider strips the trailing ``x`` from each ticker, casefolds it, and matches
the CoinGecko ``symbol`` field. So ``NVDAx`` finds ``nvda`` and ``SPCXx`` finds
``spcx``.

Market cap is not requested here. We compute it later as price times the scaled
supply from the chain provider. Traded volume is ignored as well. The screen
needs price and 24-hour change only.

The module holds no state and stores nothing.

Key resolution, in order:

1. The ``COINGECKO_API_KEY`` environment variable, which is what Vercel sets.
2. ``modules/market_key.py``, a git-ignored file that holds one raw string.

An empty value counts as missing. No key means a clear failure, never a silent
keyless call.

Run locally::

    python3 modules/market_reader.py
    python3 -m modules.market_reader
    ./modules/market_reader.py

Environment:

- ``COINGECKO_API_KEY`` the API key.
- ``COINGECKO_API_BASE`` optional base URL override, used by local tests.
"""  # noqa: EXE001

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Final

try:  # Package import, used by the Vercel functions and by python3 -m modules.market_reader
    from modules.tickers import ASSETS
except ImportError:  # Direct run: python3 modules/market_reader.py puts modules/ on the path
    from tickers import ASSETS

__all__ = [
    "DEFAULT_API_BASE",
    "ISSUER_ID",
    "KEY_ENV_VAR",
    "MarketData",
    "MarketError",
    "get_market_data",
    "main",
    "resolve_api_key",
]

KEY_ENV_VAR: Final[str] = "COINGECKO_API_KEY"
API_BASE_ENV_VAR: Final[str] = "COINGECKO_API_BASE"
DEFAULT_API_BASE: Final[str] = "https://pro-api.coingecko.com/api/v3"
ISSUER_ID: Final[str] = "xstocks-ecosystem"
PAGE_SIZE: Final[int] = 250
REQUEST_TIMEOUT_SECONDS: Final[float] = 20.0
RETRY_ATTEMPTS: Final[int] = 3
RETRY_DELAY_SECONDS: Final[float] = 2.0

# "NVDAx" -> "nvda", so a CoinGecko symbol can find our ticker.
_TICKER_BY_SYMBOL: Final[dict[str, str]] = {
    ticker[:-1].casefold(): ticker for ticker in ASSETS if ticker.endswith("x")
}


class MarketError(RuntimeError):
    """Raised when the market provider cannot obtain usable data."""


@dataclass(frozen=True, slots=True)
class MarketData:
    """Market figures for one tokenized stock.

    Attributes:
        ticker: xStock symbol, for example ``NVDAx``.
        price_usd: Last price in US dollars.
        change_24h_percent: Price change over 24 hours, when reported.
        fetched_at: When the read happened, in UTC.
    """

    ticker: str
    price_usd: Decimal
    change_24h_percent: Decimal | None
    fetched_at: datetime


def _key_from_file() -> str:
    """Return the key from the git-ignored file, or an empty string."""
    try:
        from modules.market_key import COINGECKO_API_KEY  # type: ignore[import-not-found]
    except ImportError:
        try:
            from market_key import COINGECKO_API_KEY  # type: ignore[import-not-found]
        except ImportError:
            return ""
    return COINGECKO_API_KEY.strip() if isinstance(COINGECKO_API_KEY, str) else ""


def resolve_api_key() -> str:
    """Return the CoinGecko key, preferring the environment.

    Returns:
        The key as a non-empty string.

    Raises:
        MarketError: When neither source holds a key.
    """
    from_env = os.environ.get(KEY_ENV_VAR, "").strip()
    if from_env:
        return from_env

    from_file = _key_from_file()
    if from_file:
        return from_file

    raise MarketError(
        f"key not found: set {KEY_ENV_VAR} or paste the key into modules/market_key.py"
    )


def _api_base() -> str:
    """Return the API base URL, honouring the optional override."""
    override = os.environ.get(API_BASE_ENV_VAR, "").strip()
    return (override or DEFAULT_API_BASE).rstrip("/")


def _get_json(url: str, api_key: str) -> object:
    """GET a JSON document with a retry on throttling."""
    headers = {
        "Accept": "application/json",
        "User-Agent": "multipliers-on-solana",
        "x-cg-pro-api-key": api_key,
    }
    last_error = "no attempt made"

    for attempt in range(RETRY_ATTEMPTS):
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503) and attempt + 1 < RETRY_ATTEMPTS:
                time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))
                last_error = f"HTTP {error.code}"
                continue
            detail = error.read().decode("utf-8", "replace")[:200] if error.fp else ""
            raise MarketError(f"CoinGecko answered HTTP {error.code}: {detail}") from error
        except urllib.error.URLError as error:
            raise MarketError(f"CoinGecko unreachable: {error.reason}") from error

    raise MarketError(f"CoinGecko stayed busy: {last_error}")


def _decimal_from(value: object) -> Decimal | None:
    """Convert a JSON number to Decimal, or None when absent or unusable."""
    if value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _parse_item(item: object, fetched_at: datetime) -> MarketData | None:
    """Turn one market row into MarketData, or None when it cannot be used."""
    if not isinstance(item, dict):
        return None

    raw_symbol = item.get("symbol")
    if not isinstance(raw_symbol, str):
        return None

    ticker = _TICKER_BY_SYMBOL.get(raw_symbol.casefold())
    if ticker is None:
        return None

    market = item.get("tokenized_market_data")
    if not isinstance(market, dict):
        return None

    price = _decimal_from(market.get("current_price"))
    if price is None:
        return None

    return MarketData(
        ticker=ticker,
        price_usd=price,
        change_24h_percent=_decimal_from(market.get("price_change_percentage_24h")),
        fetched_at=fetched_at,
    )


def get_market_data(
    *,
    api_key: str | None = None,
    api_base: str | None = None,
    now: datetime | None = None,
) -> dict[str, MarketData | None]:
    """Read market data for every ticker in the registry.

    Args:
        api_key: Optional key override. Defaults to the environment, then file.
        api_base: Optional base URL override. Defaults to the environment value.
        now: Optional clock, recorded as the read time.

    Returns:
        A mapping of ticker to MarketData. A value of None means the provider
        returned no usable row for that ticker.

    Raises:
        MarketError: When the key is missing or the provider fails.
    """
    key = api_key or resolve_api_key()
    base = (api_base or _api_base()).rstrip("/")
    fetched_at = now or datetime.now(tz=timezone.utc)  # noqa: UP017

    query = urllib.parse.urlencode({"issuer": ISSUER_ID, "per_page": PAGE_SIZE})
    payload = _get_json(f"{base}/rwas/markets?{query}", key)

    if not isinstance(payload, list):
        raise MarketError("CoinGecko answered with an unexpected payload")

    found: dict[str, MarketData] = {}
    for item in payload:
        row = _parse_item(item, fetched_at)
        if row is not None:
            found[row.ticker] = row

    return {ticker: found.get(ticker) for ticker in ASSETS}


def main() -> int:
    """Print the live market figures for every supported ticker."""
    started = time.monotonic()
    try:
        rows = get_market_data()
    except MarketError as error:
        print(f"market read failed: {error}", file=sys.stderr)
        return 1
    elapsed_ms = (time.monotonic() - started) * 1000

    header = f"{'ticker':8} {'price usd':>12} {'24h change':>12}"
    print(header)
    print("-" * len(header))

    missing = 0
    for ticker, row in rows.items():
        if row is None:
            missing += 1
            print(f"{ticker:8} {'no data':>12}")
            continue
        change = "-" if row.change_24h_percent is None else f"{row.change_24h_percent:+.2f}%"
        print(f"{ticker:8} {row.price_usd:>12,.2f} {change:>12}")

    print("-" * len(header))
    print(f"{len(rows)} tickers, {missing} without data, read in {elapsed_ms:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
