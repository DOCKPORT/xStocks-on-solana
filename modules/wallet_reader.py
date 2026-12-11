#!/usr/bin/env python3
"""Wallet provider for Multipliers on Solana.

Answers one question: which of our supported xStocks does this Solana address
hold, and what does the multiplier do to each balance?

The query is inverted on purpose. Finding every token a wallet holds needs
``getProgramAccounts``, which the public endpoint blocks. So we ask one program
question instead: which Token-2022 accounts does this wallet own? We then keep
only the mints in ``modules/tickers.py``.

Two reads per lookup, in this order:

- The wallet balances, from one ``getTokenAccountsByOwner`` call scoped to the
  Token-2022 program. The response lists every Token-2022 account the wallet
  owns; we keep the ones whose mint is in our table and sum per mint. A wallet
  can hold several accounts for one mint.
- The multiplier and decimals for the held mints only, from
  ``modules/chain_reader.py``, in one batched call. A wallet with no tracked
  mint returns before this read, so it never touches the chain.

Raw balance to displayed balance::

    tokens = raw / 10 ** decimals
    multiplied = tokens * effective multiplier

The printout shows the token amount, not the base unit integer. So 467438583
base units at 8 decimals prints as 4.67438583. The exact integer stays in
``WalletHolding.raw_amount`` for the future JSON payload.

Run locally::

    python3 modules/wallet_reader.py
    python3 modules/wallet_reader.py <address>
    python3 -m modules.wallet_reader

Environment:

- ``SOLANA_RPC_URL`` overrides the public endpoint. No key is required.
"""  # noqa: EXE001

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from decimal import Decimal
from typing import Final

try:  # Package import, used by the Vercel functions and by python3 -m modules.wallet_reader
    from modules.chain_reader import DEFAULT_RPC_URL, ChainError, get_chain_data
    from modules.tickers import ASSETS
except ImportError:  # Direct run: python3 modules/wallet_reader.py puts modules/ on the path
    from chain_reader import DEFAULT_RPC_URL, ChainError, get_chain_data
    from tickers import ASSETS

__all__ = [
    "WalletError",
    "WalletHolding",
    "get_holdings",
    "main",
]

RPC_ENV_VAR: Final[str] = "SOLANA_RPC_URL"
COMMITMENT: Final[str] = "confirmed"
RPC_TIMEOUT_SECONDS: Final[float] = 20.0
RETRY_ATTEMPTS: Final[int] = 3
RETRY_DELAY_SECONDS: Final[float] = 2.0
PUBLIC_KEY_BYTES: Final[int] = 32
TOKEN_2022_PROGRAM_ID: Final[str] = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"

_BASE58_ALPHABET: Final[str] = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BASE58_INDEX: Final[dict[str, int]] = {
    character: index for index, character in enumerate(_BASE58_ALPHABET)
}


class WalletError(RuntimeError):
    """Raised when the address is unusable or the RPC call fails."""


@dataclass(frozen=True, slots=True)
class WalletHolding:
    """One supported asset held by a wallet.

    Attributes:
        ticker: xStock symbol, for example ``KOx``.
        mint: Solana mint address.
        decimals: Base unit exponent for the mint.
        raw_amount: Base units held, summed across every account for the mint.
        multiplier: Effective multiplier the chain applies right now.
    """

    ticker: str
    mint: str
    decimals: int
    raw_amount: int
    multiplier: Decimal

    @property
    def tokens(self) -> Decimal:
        """Balance in whole tokens, before the multiplier applies."""
        return Decimal(self.raw_amount) / (Decimal(10) ** self.decimals)

    @property
    def multiplied_tokens(self) -> Decimal:
        """Balance in whole tokens after the effective multiplier applies."""
        return self.tokens * self.multiplier

    @property
    def gain(self) -> Decimal:
        """Extra tokens the multiplier has added to the balance."""
        return self.multiplied_tokens - self.tokens


def _endpoint() -> str:
    """Return the RPC endpoint, preferring the environment override."""
    override = os.environ.get(RPC_ENV_VAR, "").strip()
    return override or DEFAULT_RPC_URL


def _decode_base58(value: str) -> bytes | None:
    """Decode a base58 string to bytes, or None when a character is invalid."""
    if not value:
        return None

    number = 0
    for character in value:
        index = _BASE58_INDEX.get(character)
        if index is None:
            return None
        number = number * 58 + index

    decoded = number.to_bytes((number.bit_length() + 7) // 8, "big") if number else b""
    leading_zeros = len(value) - len(value.lstrip("1"))
    return b"\x00" * leading_zeros + decoded


def is_valid_address(address: str) -> bool:
    """Return True when the text is a base58 32-byte Solana address."""
    decoded = _decode_base58(address.strip())
    return decoded is not None and len(decoded) == PUBLIC_KEY_BYTES


def _validate_address(address: str) -> str:
    """Return the cleaned address, or raise WalletError when it is unusable."""
    cleaned = address.strip()
    if not cleaned:
        raise WalletError("no address given")
    if not is_valid_address(cleaned):
        raise WalletError(f"not a Solana address: {cleaned}")
    return cleaned


def _post_json(url: str, payload: dict[str, object]) -> dict[str, object]:
    """POST a JSON body and return the decoded response, retrying on 429."""
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    last_error = "no attempt made"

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
            raise WalletError(f"RPC request failed with HTTP {error.code}") from error
        except urllib.error.URLError as error:
            raise WalletError(f"RPC endpoint unreachable: {error.reason}") from error

        if not isinstance(decoded, dict):
            raise WalletError("RPC answered with an unexpected payload")

        rpc_error = decoded.get("error")
        if isinstance(rpc_error, dict):
            code = rpc_error.get("code")
            if code == 429 and attempt + 1 < RETRY_ATTEMPTS:
                time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))
                last_error = "RPC error 429"
                continue
            raise WalletError(f"RPC error {code}: {rpc_error.get('message', 'unknown')}")

        return decoded

    raise WalletError(f"RPC kept answering too many requests: {last_error}")


def _balances_for_owner(url: str, address: str, wanted_mints: set[str]) -> dict[str, int]:
    """Sum base units per supported mint held by one wallet.

    One call scoped to the Token-2022 program. Accounts for any other mint are
    ignored. A wallet can own several accounts for the same mint, so amounts
    are added together.
    """
    payload: dict[str, object] = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getTokenAccountsByOwner",
        "params": [
            address,
            {"programId": TOKEN_2022_PROGRAM_ID},
            {"encoding": "jsonParsed", "commitment": COMMITMENT},
        ],
    }
    decoded = _post_json(url, payload)

    result = decoded.get("result")
    if not isinstance(result, dict):
        raise WalletError("RPC answered without a result object")

    accounts = result.get("value")
    if not isinstance(accounts, list):
        raise WalletError("RPC answered without an account list")

    balances: dict[str, int] = {}
    for entry in accounts:
        if not isinstance(entry, dict):
            continue
        account = entry.get("account")
        if not isinstance(account, dict):
            continue
        data = account.get("data")
        if not isinstance(data, dict):
            continue
        parsed = data.get("parsed")
        if not isinstance(parsed, dict):
            continue
        info = parsed.get("info")
        if not isinstance(info, dict):
            continue
        mint = info.get("mint")
        if not isinstance(mint, str) or mint not in wanted_mints:
            continue
        amount = info.get("tokenAmount")
        if not isinstance(amount, dict):
            continue
        balances[mint] = balances.get(mint, 0) + int(str(amount.get("amount", "0")))

    return balances


def get_holdings(
    address: str,
    *,
    rpc_url: str | None = None,
) -> list[WalletHolding]:
    """Return the supported assets the address holds, ordered by ticker.

    Args:
        address: Solana address to inspect.
        rpc_url: Optional endpoint override. Defaults to the environment value.

    Returns:
        Holdings with a non-zero balance. An empty list means the wallet holds
        none of the supported assets.

    Raises:
        WalletError: When the address is invalid or the RPC call fails.
    """
    owner = _validate_address(address)
    endpoint = (rpc_url or _endpoint()).rstrip("/")

    balances = _balances_for_owner(endpoint, owner, set(ASSETS.values()))
    if not balances:
        return []

    # Read the chain only for the mints this wallet holds, so an empty wallet
    # costs one call and a holder costs one small batch.
    held_mints = [mint for mint in ASSETS.values() if balances.get(mint, 0) > 0]
    try:
        chain_rows = get_chain_data(held_mints, rpc_url=endpoint)
    except ChainError as error:
        raise WalletError(f"chain read failed: {error}") from error

    holdings: list[WalletHolding] = []
    for ticker, mint in ASSETS.items():
        raw_amount = balances.get(mint, 0)
        if raw_amount <= 0:
            continue

        chain = chain_rows.get(mint)
        if chain is None:
            continue

        holdings.append(
            WalletHolding(
                ticker=ticker,
                mint=mint,
                decimals=chain.decimals,
                raw_amount=raw_amount,
                multiplier=chain.effective_multiplier,
            )
        )

    holdings.sort(key=lambda holding: holding.ticker)
    return holdings


def _format_amount(value: Decimal, decimals: int) -> str:
    """Render a token amount with separators and no trailing zeros."""
    text = f"{value:,.{decimals}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def _prompt_for_address() -> str:
    """Ask for an address until the user supplies one or ends input."""
    while True:
        try:
            answer = input("Solana address: ")
        except EOFError:
            raise WalletError("no address given") from None
        if answer.strip():
            return answer.strip()
        print("Enter an address, or press Ctrl-C to stop.")


def main() -> int:
    """Print the supported assets held by one address."""
    started = time.monotonic()

    try:
        address = sys.argv[1] if len(sys.argv) > 1 else _prompt_for_address()
        holdings = get_holdings(address)
    except WalletError as error:
        print(f"wallet read failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nstopped", file=sys.stderr)
        return 130

    elapsed_ms = (time.monotonic() - started) * 1000
    print(f"address: {address.strip()}")
    print()

    if not holdings:
        print("no supported assets in this wallet")
        print(f"checked {len(ASSETS)} tickers in {elapsed_ms:.0f} ms")
        return 0

    header = f"{'ticker':8} {'amount':>22} {'multiplier':>20} {'multiplied':>22}"
    print(header)
    print("-" * len(header))
    for holding in holdings:
        print(
            f"{holding.ticker:8} {_format_amount(holding.tokens, holding.decimals):>22} "
            f"{holding.multiplier!s:>20} "
            f"{_format_amount(holding.multiplied_tokens, holding.decimals):>22}"
        )
    print("-" * len(header))
    print(f"{len(holdings)} of {len(ASSETS)} tickers held, read in {elapsed_ms:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
