"""Hardcoded ticker list for Multipliers on Solana.

One source of truth for the tickers the app lists, and their Solana mint
addresses. Scope: xStocks only. Nothing else belongs here. No fetching,
no calls, no lookups. Other modules import this table and pass the values
to the Solana RPC and CoinGecko clients.

The trailing "x" is the xStock suffix and stays lowercase.

Every address below was read from mainnet on 2026-12-04 with
``getMultipleAccounts`` and ``jsonParsed`` encoding. Each account met all
four checks: owned by the Token-2022 program, ``tokenMetadata.symbol`` equal
to the ticker, a ``scaledUiAmountConfig`` extension present, and Backed
``S7vYFFWH6BjJyEsdrPQpqpYTqLTrPRK6KW3VwsJuRaS`` as the multiplier authority.
Decimals read 8 on all 21 mints.
"""

from typing import Final

ASSETS: Final[dict[str, str]] = {
    "NVDAx": "Xsc9qvGR1efVDFGLrVsmkzv3qi45LTBjeUKSPmx9qEh",
    "STRCx": "Xs78JED6PFZxWc2wCEPspZW9kL3Se5J7L5TChKgsidH",
    "CRCLx": "XsueG8BtpquVJX9LVLLEGuViXUungE6WmK5YZ3p3bd1",
    "SPYx": "XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W",
    "QQQx": "Xs8S1uUs1zvS2p7iwtsG3b6fkhpvmwz4GYU3gWAmWHZ",
    "MSTRx": "XsP7xzNPvEHS1m6qfanPUGjNmdnmsLKEoNAnHjdxxyZ",
    "SPCXx": "Xs3oZwbHvqis4NYcf4YKWmEia2eC84wSiVrcYcTqpH8",
    "TSLAx": "XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB",
    "GOOGLx": "XsCPL9dNWBMvFtTmwcCA5v3xWPSMEBCszbQdiLLq6aN",
    "INTCx": "XshPgPdXFRWB8tP1j82rebb2Q9rPgGX37RuqzohmArM",
    "MUx": "XsQLZycSZ7QnBBdBXQaTbQdiUcbRqjNJgyBGAMzhHav",
    "SNDKx": "Xswbpc8UqU6e1j9QZEWCjBMjyvz4twqD7PCy6j2e7jj",
    "AAPLx": "XsbEhLAtcf6HdfpFZ5xEMdqW8nfAvcsP5bdudRLJzJp",
    "COINx": "Xs7ZdzSHLU9ftNJsii5fCeJhoRWSC32SQGzGQtePxNu",
    "AMZNx": "Xs3eBt7uRfJX8QUs4suhyU8p2M6DoUDrJyWBa8LLZsg",
    "METAx": "Xsa62P5mvPszXL1krVUnU5ar38bBSVcWAB6fmPCo5Zu",
    "HOODx": "XsvNBAYkrDRNhA7wPHQfX3ZUXZyZLdnCQDfHZ56bzpg",
    "MSFTx": "XspzcW1PRtgf6Wj92HCiZdjzKCyFekVD8P5Ueh3dRMX",
    "AMDx": "XsXcJ6GZ9kVnjqGsjBnktRcuwMBmvKWh8S93RefZ1rF",
    "MCDx": "XsqE9cRRpzxcGKDXj1BJ7Xmg4GRhZoyY1KpmGSxAWT2",
    "KOx": "XsaBXg8dU5cPM6ehmVctMkVqoiRG2ZjMo1cyBJ3AykQ",
}

TICKERS: Final[tuple[str, ...]] = tuple(ASSETS)
