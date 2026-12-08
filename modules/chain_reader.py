#!/usr/bin/env python3
"""Chain provider for Multipliers on Solana.

Reads on-chain data for the supported xStocks from Solana RPC. One
``getMultipleAccounts`` call covers the whole set, because the method accepts
up to 100 addresses and returns results in request order.

The module holds no state and stores nothing. Every call reads live chain data.

What one mint account gives us:

- ``decimals`` and ``supply`` from the parsed mint info.
- The ``scaledUiAmountConfig`` extension, which carries the current multiplier,
  the pending multiplier and the pending effective timestamp.

Effective multiplier rule, proven on KOx and STRCx:

- If the pending timestamp lies in the past, the pending value is active.
- Otherwise the current value is active.
- A mint without the extension behaves as multiplier 1.

Run locally, any of these three ways::

    python3 -m modules.chain_reader
    python3 modules/chain_reader.py
    ./modules/chain_reader.py

Environment:

- ``SOLANA_RPC_URL`` overrides the public endpoint. No key is required.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Final

try:  # Package import, used by the Vercel functions and by python3 -m modules.chain_reader
    from modules.tickers import ASSETS
except ImportError:  # Direct run: python3 modules/chain_reader.py puts modules/ on the path
    from tickers import ASSETS

__all__ = [
    "DEFAULT_RPC_URL",
    "ChainData",
    "ChainError",
    "get_chain_data",
    "get_chain_data_for_all",
    "main",
]

DEFAULT_RPC_URL: Final[str] = "https://api.mainnet-beta.solana.com"
RPC_ENV_VAR: Final[str] = "SOLANA_RPC_URL"
COMMITMENT: Final[str] = "confirmed"
RPC_TIMEOUT_SECONDS: Final[float] = 20.0
MAX_ACCOUNTS_PER_CALL: Final[int] = 100
RETRY_ATTEMPTS: Final[int] = 3
RETRY_DELAY_SECONDS: Final[float] = 2.0
_ONE: Final[Decimal] = Decimal(1)


class ChainError(RuntimeError):
    """Raised when the RPC endpoint answers with an error or unusable data."""


@dataclass(frozen=True, slots=True)
class ChainData:
    """On-chain figures for one tokenized stock.

    Attributes:
        ticker: xStock symbol, for example ``NVDAx``.
        mint: Solana mint address.
        decimals: Base unit exponent for the mint.
        raw_supply: Supply in base units, as reported by the mint account.
        multiplier: The ``multiplier`` field of the scaled UI amount extension.
        pending_multiplier: The ``newMultiplier`` field.
        pending_effective_at: When the pending value becomes active, in UTC.
        effective_multiplier: The value the chain applies right now.
        pending_scheduled: True when a different multiplier waits for a future date.
        has_scaled_extension: False when the mint carries no multiplier.
    """

    ticker: str
    mint: str
    decimals: int
    raw_supply: int
    multiplier: Decimal
    pending_multiplier: Decimal
    pending_effective_at: datetime | None
    effective_multiplier: Decimal
    pending_scheduled: bool
    has_scaled_extension: bool

    @property
    def supply(self) -> Decimal:
        """Supply in whole tokens, before the multiplier applies."""
        return Decimal(self.raw_supply) / (Decimal(10) ** self.decimals)

    @property
    def scaled_supply(self) -> Decimal:
        """Supply in whole tokens after the effective multiplier applies."""
        return self.supply * self.effective_multiplier


def _rpc_url() -> str:
    """Return the RPC endpoint, preferring the environment override."""
    override = os.environ.get(RPC_ENV_VAR, "").strip()
    return override or DEFAULT_RPC_URL


def _post_json(url: str, payload: dict[str, object]) -> dict[str, object]:
    """POST a JSON body and return the decoded response, retrying on 429."""
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    last_error: str = "no attempt made"

    for attempt in range(RETRY_ATTEMPTS):
        request = urllib.request.Request(url, data=body, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=RPC_TIMEOUT_SECONDS) as response:
                decoded = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code == 429 and attempt + 1 < RETRY_ATTEMPTS:
                time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))
                last_error = "HTTP 429"
                continue
            raise ChainError(f"RPC request failed with HTTP {error.code}") from error
        except urllib.error.URLError as error:
            raise ChainError(f"RPC endpoint unreachable: {error.reason}") from error

        if not isinstance(decoded, dict):
            raise ChainError("RPC answered with an unexpected payload")

        rpc_error = decoded.get("error")
        if isinstance(rpc_error, dict):
            code = rpc_error.get("code")
            if code == 429 and attempt + 1 < RETRY_ATTEMPTS:
                time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))
                last_error = "RPC error 429"
                continue
            message = rpc_error.get("message", "unknown error")
            raise ChainError(f"RPC error {code}: {message}")

        return decoded

    raise ChainError(f"RPC kept answering too many requests: {last_error}")


def _decimal(value: object, field: str, ticker: str) -> Decimal:
    """Convert an RPC string number to Decimal with a clear failure message."""
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError) as error:
        raise ChainError(f"{ticker}: unusable {field} value {value!r}") from error


def _parse_account(ticker: str, mint: str, account: dict[str, object], now: datetime) -> ChainData:
    """Turn one parsed mint account into ChainData."""
    data = account.get("data")
    if not isinstance(data, dict):
        raise ChainError(f"{ticker}: mint account carries no parsed data")

    parsed = data.get("parsed")
    if not isinstance(parsed, dict):
        raise ChainError(f"{ticker}: mint account carries no parsed section")

    info = parsed.get("info")
    if not isinstance(info, dict):
        raise ChainError(f"{ticker}: mint account carries no info section")

    decimals = int(info.get("decimals", 0))
    raw_supply = int(str(info.get("supply", "0")))

    extensions = info.get("extensions") or []
    scaled: dict[str, object] | None = None
    if isinstance(extensions, list):
        for extension in extensions:
            if not isinstance(extension, dict):
                continue
            if extension.get("extension") != "scaledUiAmountConfig":
                continue
            state = extension.get("state")
            scaled = state if isinstance(state, dict) else None
            break

    if scaled is None:
        return ChainData(
            ticker=ticker,
            mint=mint,
            decimals=decimals,
            raw_supply=raw_supply,
            multiplier=_ONE,
            pending_multiplier=_ONE,
            pending_effective_at=None,
            effective_multiplier=_ONE,
            pending_scheduled=False,
            has_scaled_extension=False,
        )

    multiplier = _decimal(scaled.get("multiplier", "1"), "multiplier", ticker)
    pending_multiplier = _decimal(scaled.get("newMultiplier", "1"), "newMultiplier", ticker)
    timestamp = int(scaled.get("newMultiplierEffectiveTimestamp", 0) or 0)
    pending_effective_at = (
        datetime.fromtimestamp(timestamp, tz=timezone.utc) if timestamp else None  # noqa: UP017
    )

    effective = pending_multiplier if pending_effective_at and pending_effective_at <= now else multiplier
    pending_scheduled = (
        pending_effective_at is not None
        and pending_effective_at > now
        and pending_multiplier != multiplier
    )

    return ChainData(
        ticker=ticker,
        mint=mint,
        decimals=decimals,
        raw_supply=raw_supply,
        multiplier=multiplier,
        pending_multiplier=pending_multiplier,
        pending_effective_at=pending_effective_at,
        effective_multiplier=effective,
        pending_scheduled=pending_scheduled,
        has_scaled_extension=True,
    )


def get_chain_data(
    mints: Sequence[str],
    *,
    rpc_url: str | None = None,
    now: datetime | None = None,
) -> dict[str, ChainData | None]:
    """Read on-chain data for the given mint addresses.

    Args:
        mints: Mint addresses to read, in the order you want them returned.
        rpc_url: Optional endpoint override. Defaults to the environment value.
        now: Optional clock, used to resolve the effective multiplier.

    Returns:
        A mapping of mint address to ChainData. A value of None means the
        account does not exist, and the rest of the batch stays usable.

    Raises:
        ChainError: When the endpoint fails or returns unusable data.
    """
    if not mints:
        return {}

    endpoint = rpc_url or _rpc_url()
    clock = now or datetime.now(tz=timezone.utc)  # noqa: UP017
    addresses = [mint.strip() for mint in mints]
    results: dict[str, ChainData | None] = {}

    for start in range(0, len(addresses), MAX_ACCOUNTS_PER_CALL):
        chunk = addresses[start : start + MAX_ACCOUNTS_PER_CALL]
        payload: dict[str, object] = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getMultipleAccounts",
            "params": [chunk, {"encoding": "jsonParsed", "commitment": COMMITMENT}],
        }
        decoded = _post_json(endpoint, payload)

        result = decoded.get("result")
        if not isinstance(result, dict):
            raise ChainError("RPC answered without a result object")

        values = result.get("value")
        if not isinstance(values, list) or len(values) != len(chunk):
            raise ChainError("RPC returned a different number of accounts than requested")

        for mint, account in zip(chunk, values):
            ticker = next((name for name, address in ASSETS.items() if address == mint), mint)
            if account is None:
                results[mint] = None
                continue
            if not isinstance(account, dict):
                raise ChainError(f"{ticker}: account entry is not an object")
            results[mint] = _parse_account(ticker, mint, account, clock)

    return results


def get_chain_data_for_all(*, now: datetime | None = None) -> dict[str, ChainData | None]:
    """Read on-chain data for every ticker in the registry, keyed by ticker."""
    by_mint = get_chain_data(list(ASSETS.values()), now=now)
    return {ticker: by_mint.get(mint) for ticker, mint in ASSETS.items()}


def main() -> int:
    """Print the live chain figures for every supported ticker."""
    started = time.monotonic()
    try:
        rows = get_chain_data_for_all()
    except ChainError as error:
        print(f"chain read failed: {error}", file=sys.stderr)
        return 1
    elapsed_ms = (time.monotonic() - started) * 1000

    header = f"{'ticker':8} {'supply':>16} {'multiplier':>20} {'scaled supply':>16}  scheduled next"
    print(header)
    print("-" * len(header))

    unavailable = 0
    for ticker, row in rows.items():
        if row is None:
            unavailable += 1
            print(f"{ticker:8} {'unavailable':>16}")
            continue
        scheduled = ""
        if row.pending_scheduled and row.pending_effective_at is not None:
            scheduled = f"{row.pending_multiplier} on {row.pending_effective_at:%Y-%m-%d %H:%M} UTC"
        print(
            f"{ticker:8} {row.supply:>16,.2f} {row.effective_multiplier!s:>20} "
            f"{row.scaled_supply:>16,.2f}  {scheduled}"
        )

    print("-" * len(header))
    print(f"{len(rows)} tickers, {unavailable} unavailable, read in {elapsed_ms:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
