#!/usr/bin/env python3
"""Category bank for xStocks on Solana.

One source of truth for the sector and the industry of every ticker we track.
The data lives in ``data/xstocks-categories.json`` as a single map: ticker to a
sector and an industry.

Two jobs in one file:

- **Imported.** Reads the bank once and builds the map. No network, no writes.
  A missing or empty bank raises, so a broken file never looks like a missing
  category.
- **Run directly.** Rebuilds the bank from the upstream asset list and writes the
  file::

      python3 modules/categories.py

How the refresh matches. The upstream list carries one row per xStock symbol,
with ``sector`` and ``industry`` filled for a company and ``ETF`` for a fund.
We keep only the tickers in our own bank, matched on the exact symbol.

Three rules cover the edges:

1. A fund takes ``ETF`` for both fields, because the upstream industry is empty.
2. A company whose industry is empty takes the sector name, because a screen
   that groups by industry must still show the holding.
3. A ticker the upstream file does not list takes the value in
   ``data/category-overrides.json``, or ``Unclassified`` when that file holds no
   row for it.

The override file is a committed JSON map: ticker to a sector and an industry.
It applies last, so a refresh never wipes a manual value. A refresh prints one
note for an override ticker that is not in the bank, so a typo surfaces.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Final

try:  # Package import, used by the Vercel functions and by python3 -m modules.categories
    from modules.tickers import ASSETS
except ImportError:  # Direct run: python3 modules/categories.py puts modules/ on the path
    from tickers import ASSETS

__all__ = [
    "CATEGORIES",
    "CATEGORY_PATH",
    "ETF_LABEL",
    "OVERRIDE_PATH",
    "UNKNOWN_LABEL",
    "UPSTREAM_URL",
    "CategoryError",
    "load_overrides",
    "main",
]

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parent.parent
CATEGORY_PATH: Final[Path] = PROJECT_ROOT / "data" / "xstocks-categories.json"
OVERRIDE_PATH: Final[Path] = PROJECT_ROOT / "data" / "category-overrides.json"

UPSTREAM_URL: Final[str] = (
    "https://raw.githubusercontent.com/DOCKPORT/xStocks-Terminal/main/data/xstocks-assets.json"
)
ETF_LABEL: Final[str] = "ETF"
UNKNOWN_LABEL: Final[str] = "Unclassified"
REQUEST_TIMEOUT_SECONDS: Final[float] = 30.0


class CategoryError(RuntimeError):
    """Raised when the local bank is unusable."""


def load_categories(*, required: bool = True) -> dict[str, dict[str, str]]:
    """Read the local bank and return ticker to sector and industry.

    Args:
        required: When True, a missing file raises. The first refresh runs
            before the file exists, so that path reads with False.

    Raises:
        CategoryError: When the file is missing and required, or unreadable, or
            empty.
    """
    if not CATEGORY_PATH.is_file():
        if required:
            raise CategoryError(f"category bank missing: {CATEGORY_PATH}")
        print(
            f"category bank missing: run python3 modules/categories.py to build {CATEGORY_PATH}",
            file=sys.stderr,
        )
        return {}

    try:
        raw = json.loads(CATEGORY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CategoryError(f"category bank unreadable: {error}") from error

    if not isinstance(raw, dict) or not raw:
        raise CategoryError(f"category bank empty: {CATEGORY_PATH}")

    categories: dict[str, dict[str, str]] = {}
    for ticker, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        sector = str(entry.get("sector") or UNKNOWN_LABEL)
        industry = str(entry.get("industry") or sector)
        categories[str(ticker)] = {"sector": sector, "industry": industry}

    return categories


CATEGORIES: Final[dict[str, dict[str, str]]] = load_categories(required=False)


def load_overrides() -> dict[str, dict[str, str]]:
    """Read the override file and return ticker to sector and industry.

    The file holds the tickers the upstream list does not cover, so a refresh
    never guesses. A missing file is not an error: the refresh then relies on
    the upstream list alone.

    Raises:
        CategoryError: When the file exists but is unreadable, holds no map, or
            holds a row that is not an object.
    """
    if not OVERRIDE_PATH.is_file():
        print(
            f"override file missing: {OVERRIDE_PATH.name} adds no manual value",
            file=sys.stderr,
        )
        return {}

    try:
        raw = json.loads(OVERRIDE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CategoryError(f"override file unreadable: {error}") from error

    if not isinstance(raw, dict):
        raise CategoryError(f"override file holds {type(raw).__name__}, not a map")

    overrides: dict[str, dict[str, str]] = {}
    for ticker, entry in raw.items():
        if not isinstance(entry, dict):
            raise CategoryError(f"override row for {ticker!r} is not an object")

        sector = str(entry.get("sector") or UNKNOWN_LABEL)
        industry = str(entry.get("industry") or sector)
        overrides[str(ticker)] = {"sector": sector, "industry": industry}

    return overrides


def _fetch_upstream() -> list[object]:
    """Read the upstream asset list."""
    import urllib.error
    import urllib.request

    request = urllib.request.Request(
        UPSTREAM_URL,
        headers={"Accept": "application/json", "User-Agent": "xstocks-on-solana"},
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError) as error:
        raise CategoryError(f"upstream read failed: {error}") from error

    if not isinstance(payload, list):
        raise CategoryError("upstream answered with an unexpected payload")
    return payload


def build_categories() -> dict[str, dict[str, str]]:
    """Build the map from the upstream list and the override file."""
    rows = _fetch_upstream()
    by_symbol = {
        str(row.get("symbol")): row
        for row in rows
        if isinstance(row, dict) and row.get("symbol")
    }

    categories: dict[str, dict[str, str]] = {}
    for ticker in ASSETS:
        row = by_symbol.get(ticker)
        if row is None:
            categories[ticker] = {"sector": UNKNOWN_LABEL, "industry": UNKNOWN_LABEL}
            continue

        sector = str(row.get("sector") or UNKNOWN_LABEL)
        industry = str(row.get("industry") or sector)
        if sector == ETF_LABEL:
            industry = ETF_LABEL
        categories[ticker] = {"sector": sector, "industry": industry}

    # The override file wins, so a refresh keeps a manual value.
    overrides = load_overrides()
    stray = sorted(ticker for ticker in overrides if ticker not in ASSETS)
    if stray:
        print(f"override tickers not in the bank: {', '.join(stray)}", file=sys.stderr)
    for ticker, entry in overrides.items():
        if ticker in categories:
            categories[ticker] = dict(entry)

    return categories


def main() -> int:
    """Rebuild the bank and report what changed."""
    try:
        fresh = build_categories()
    except CategoryError as error:
        print(f"category refresh failed: {error}", file=sys.stderr)
        return 1

    previous: dict[str, dict[str, str]] = {}
    if CATEGORY_PATH.is_file():
        try:
            previous = load_categories()
        except CategoryError:
            previous = {}

    CATEGORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATEGORY_PATH.write_text(
        json.dumps(dict(sorted(fresh.items())), indent=2) + "\n", encoding="utf-8"
    )

    added = sorted(set(fresh) - set(previous))
    dropped = sorted(set(previous) - set(fresh))
    changed = sorted(
        ticker for ticker in fresh if ticker in previous and fresh[ticker] != previous[ticker]
    )
    unknown = sorted(t for t, entry in fresh.items() if entry["sector"] == UNKNOWN_LABEL)

    print(f"wrote {CATEGORY_PATH.relative_to(PROJECT_ROOT)}")
    print(f"{len(fresh)} tickers, {len(added)} new, {len(dropped)} dropped, {len(changed)} changed")
    if changed:
        print(f"changed: {', '.join(changed)}")
    if unknown:
        print(f"unclassified: {', '.join(unknown)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
