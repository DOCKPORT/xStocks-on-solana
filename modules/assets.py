"""Hardcoded asset list for Multipliers on Solana.

One source of truth for the tickers the app lists. Scope: xStocks only.
Nothing else belongs here. No fetching, no calls, no lookups.

The trailing "x" is the xStock suffix and stays lowercase.
"""

from typing import Final

TICKERS: Final[tuple[str, ...]] = (
    "NVDAx",
    "STRCx",
    "CRCLx",
    "SPYx",
    "QQQx",
    "MSTRx",
    "SPCXx",
    "TSLAx",
    "GOOGLx",
    "INTCx",
    "MUx",
    "SNDKx",
    "AAPLx",
    "COINx",
    "AMZNx",
    "METAx",
    "HOODx",
    "MSFTx",
    "AMDx",
    "MCDx",
    "KOx",
)
