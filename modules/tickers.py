#!/usr/bin/env python3
"""Ticker bank for xStocks on Solana.

One source of truth for the tickers the app tracks and their Solana mint
addresses. The data lives in ``data/xstocks.json`` as a single map: ticker to
mint. Every other module imports ``ASSETS`` or ``TICKERS`` from here.

Two jobs in one file:

- **Imported.** Reads the bank once and builds the map. No network, no writes.
  A missing or empty bank raises, so a broken file never looks like an empty
  portfolio.
- **Run directly.** Refreshes the bank from the CoinGecko RWA endpoints and
  writes the file. This is the only path that touches the network::

      python3 modules/tickers.py

How the refresh picks the right token. CoinGecko lists 128 assets for the
xStocks issuer. Each asset carries one entry per chain and per issuer, so
Nvidia alone yields four Solana tokens: xStocks, Ondo, Backpack and
Securitize. The issuer decides. The entry whose ``issuer_details.name`` reads
``xStocks`` is ours, and its ``platforms.solana`` value is the mint.

The ticker is the token's own symbol, not the RWA symbol. Most agree, but a
Hong Kong listing does not: the Tencent RWA is ``700.hk`` while the token is
``TCENTx``. The token symbol is the real xStock ticker, so it is the one we
store.

Key resolution, in order: ``COINGECKO_API_KEY`` from the environment, then
``modules/market_key.py``, which git ignores.
"""  # noqa: EXE001

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Final

__all__ = ["ASSETS", "BANK_PATH", "ISSUER_ID", "TICKERS", "BankError", "main"]

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parent.parent
BANK_PATH: Final[Path] = PROJECT_ROOT / "data" / "xstocks.json"

ISSUER_ID: Final[str] = "xstocks-ecosystem"
API_BASE: Final[str] = "https://pro-api.coingecko.com/api/v3"
KEY_ENV_VAR: Final[str] = "COINGECKO_API_KEY"
PAGE_SIZE: Final[int] = 250
REQUEST_TIMEOUT_SECONDS: Final[float] = 25.0
CALL_INTERVAL_SECONDS: Final[float] = 0.4
PROGRESS_EVERY: Final[int] = 20
USER_AGENT: Final[str] = "multipliers-on-solana"
ISSUER_NAME: Final[str] = "xstocks"


class BankError(RuntimeError):
    """Raised when the bank cannot be read or refreshed."""


def _load_bank(*, allow_missing: bool = False) -> dict[str, str]:
    """Return the bank map. Raise BankError when it is unusable."""
    if not BANK_PATH.is_file():
        if allow_missing:
            return {}
        raise BankError(f"ticker bank not found: {BANK_PATH}")

    try:
        raw = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        if allow_missing:
            return {}
        raise BankError(f"ticker bank is unreadable: {error}") from error

    if not isinstance(raw, dict):
        if allow_missing:
            return {}
        raise BankError(f"ticker bank holds {type(raw).__name__}, not a map")

    bank = {str(ticker): str(mint) for ticker, mint in raw.items() if ticker and mint}
    if not bank and not allow_missing:
        raise BankError("ticker bank is empty")
    return bank


# The refresh run has no bank on its first call, so it tolerates a missing file.
ASSETS: Final[dict[str, str]] = _load_bank(allow_missing=__name__ == "__main__")
TICKERS: Final[tuple[str, ...]] = tuple(ASSETS)


def _resolve_key() -> str:
    """Return the CoinGecko key from the environment, then from the local file."""
    from_env = os.environ.get(KEY_ENV_VAR, "").strip()
    if from_env:
        return from_env

    try:
        from modules.market_key import COINGECKO_API_KEY  # type: ignore[import-not-found]
    except ImportError:
        try:
            from market_key import COINGECKO_API_KEY  # type: ignore[import-not-found]
        except ImportError:
            COINGECKO_API_KEY = ""

    key = COINGECKO_API_KEY.strip() if isinstance(COINGECKO_API_KEY, str) else ""
    if not key:
        raise BankError(
            f"key not found: set {KEY_ENV_VAR} or paste the key into modules/market_key.py"
        )
    return key


def _get_json(url: str, key: str) -> object:
    """GET one CoinGecko document. Raise BankError on a failed call."""
    request = urllib.request.Request(
        url,
        headers={
            "accept": "application/json",
            "x-cg-pro-api-key": key,
            "user-agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:160]
        raise BankError(f"CoinGecko answered HTTP {error.code} for {url}: {detail}") from error
    except urllib.error.URLError as error:
        raise BankError(f"CoinGecko unreachable: {error.reason}") from error


def _issuer_assets(key: str) -> list[dict[str, object]]:
    """Return the issuer's RWA rows, each with id, symbol and name."""
    url = f"{API_BASE}/rwas/markets?issuer={ISSUER_ID}&per_page={PAGE_SIZE}"
    body = _get_json(url, key)
    if not isinstance(body, list) or not body:
        raise BankError("the issuer list came back empty")
    return [row for row in body if isinstance(row, dict)]


def _display_ticker(token_symbol: str) -> str:
    """Return the ticker in our casing: upper case, with a lowercase final x."""
    symbol = token_symbol.strip()
    if symbol.casefold().endswith("x") and len(symbol) > 1:
        return f"{symbol[:-1].upper()}x"
    return symbol.upper()


def _xstocks_token(rwa_id: str, key: str) -> tuple[str, str] | None:
    """Return the ticker and mint of the xStocks token for one asset.

    The issuer field decides. Other issuers publish a token for the same share
    under a different name, so the symbol alone cannot tell them apart.
    """
    body = _get_json(f"{API_BASE}/rwas/{rwa_id}?tokens=true", key)
    if not isinstance(body, dict):
        return None

    for token in body.get("tokens") or []:
        if not isinstance(token, dict):
            continue

        issuer = token.get("issuer_details")
        issuer_name = issuer.get("name") if isinstance(issuer, dict) else None
        if not isinstance(issuer_name, str) or issuer_name.casefold() != ISSUER_NAME:
            continue

        platforms = token.get("platforms")
        mint = platforms.get("solana") if isinstance(platforms, dict) else None
        symbol = token.get("symbol")
        if not isinstance(mint, str) or not mint.strip():
            continue
        if not isinstance(symbol, str) or not symbol.strip():
            continue

        return _display_ticker(symbol), mint.strip()
    return None


def _write_bank(bank: dict[str, str]) -> None:
    """Write the bank as sorted JSON, creating the folder if needed."""
    BANK_PATH.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(dict(sorted(bank.items())), indent=2, ensure_ascii=False) + "\n"
    BANK_PATH.write_text(text, encoding="utf-8")


def _report(previous: dict[str, str], current: dict[str, str]) -> None:
    """Print what the refresh changed."""
    added = sorted(set(current) - set(previous))
    removed = sorted(set(previous) - set(current))
    changed = sorted(
        ticker
        for ticker in set(current) & set(previous)
        if current[ticker] != previous[ticker]
    )

    print(f"Bank: {len(current)} tickers")
    print(f"  New: {len(added)}" + (f" ({', '.join(added[:12])})" if added else ""))
    print(f"  Dropped: {len(removed)}" + (f" ({', '.join(removed[:12])})" if removed else ""))
    print(f"  Mint changed: {len(changed)}" + (f" ({', '.join(changed[:12])})" if changed else ""))


def refresh() -> int:
    """Rebuild the bank from CoinGecko and write it. Return an exit code."""
    key = _resolve_key()
    previous = _load_bank(allow_missing=True)

    rows = _issuer_assets(key)
    print(f"Fetching tokens for {len(rows)} assets, {CALL_INTERVAL_SECONDS}s between calls...")

    bank: dict[str, str] = {}
    for index, row in enumerate(rows, start=1):
        rwa_id = row.get("id")
        symbol = row.get("symbol")
        if not isinstance(rwa_id, str) or not isinstance(symbol, str) or not symbol:
            continue

        try:
            found = _xstocks_token(rwa_id, key)
        except BankError as error:
            print(f"  Warning: {rwa_id}: {error}", file=sys.stderr)
            found = None

        if found is not None:
            ticker, mint = found
            bank[ticker] = mint

        if index % PROGRESS_EVERY == 0 or index == len(rows):
            print(f"  {index}/{len(rows)}: {len(bank)} tickers")
        time.sleep(CALL_INTERVAL_SECONDS)

    if not bank:
        raise BankError("the refresh kept no ticker, so the file was left alone")

    _write_bank(bank)
    _report(previous, bank)
    print(f"Wrote {BANK_PATH}")
    return 0


def main() -> int:
    """Refresh the bank from CoinGecko."""
    try:
        return refresh()
    except (BankError, KeyboardInterrupt) as error:
        print(f"refresh failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
