# Project Brief — xStocks on Solana

Created: 2026-12-03. Pivoted: 2026-12-05.
Status: foundation document. It defines scope. Read it first.

## One-line pitch

Enter a Solana address and see your whole xStocks portfolio: what you hold, what it is worth, and how the issuer multipliers change it.

## Problem

An xStocks holder has no single view of the position. Balances sit in the wallet, prices sit on a market site, and the dividend multiplier sits on chain inside a Token-2022 extension. Each fact lives somewhere else, and the multiplied balance is invisible everywhere.

A holder sees 10.0 TSLAx in a wallet. The issuer site shows the same 10.0. Nobody shows the 1.02 multiplier that turns 10.0 into 10.2, and nobody totals the portfolio.

## Product answer

One web app for the xStocks universe on Solana.

The main feature is the portfolio. You paste an address and the app lists every supported xStock that wallet holds, with the raw balance, the multiplied balance and the dollar value. A total market value heads the screen, and an allocation chart shows how the value splits by sector.

The universe view supports it. The app also lists the tracked xStocks with price, market cap, the current multiplier and any scheduled change. That is where the multiplier mechanic becomes visible.

The multiplier is now a section of the app, not the whole app.

## Event

Long Tail hackathon by CoinGecko API and Superteam.

- Build window: 2026-12-01 to 2026-12-15, 23:59:59 UTC.
- Results: 2026-12-22.
- Four tracks, five winners each, 27,310 USDC per track: Analytics, Data and Media. AI Agents. Consumer Apps. Trading and Financial Markets.
- Primary track: Consumer Apps. Secondary track: Trading and Financial Markets.
- Every builder gets a free CoinGecko Analyst plan.

## Submission requirements

- Public GitHub repository.
- Demo video, three minutes maximum, viewable by anyone with the link.
- Project name and one-line pitch.
- Written answer: what role the CoinGecko API plays.
- Written answer: how the project uses Solana.
- Team X handles.

## Scope for the build window

In scope:

- One issuer only: xStocks, issued by Backed. CoinGecko issuer id `xstocks-ecosystem`.
- The tracked set is every xStocks asset that CoinGecko lists for the issuer and that carries a Solana token: 125 tickers. The list lives in `data/xstocks.json` and `modules/tickers.py` refreshes it on demand.
- Portfolio view first: address input, holdings, raw and multiplied balances, dollar value per asset, total value, allocation by sector.
- Universe table second: price, 24h change, market cap, multiplier, scheduled multiplier, multiplied supply.
- Explanation content that carries the multiplier narrative inside the app.

Out of scope:

- Every other issuer. CoinGecko lists about 35. We show one.
- Wallet connection. Read-only address input only.
- Trading, swaps, deposits.
- User accounts or a database.
- Cost basis, profit and loss, tax lots. We show current value, not history.

## Success criteria

- The portfolio total matches the sum of price times multiplied balance per asset.
- The multiplier on screen matches a direct RPC read.
- A holder sees the whole position in one screen, on a phone.
- The allocation chart names its groups and shows their shares.
- A clean clone deploys to Vercel with one secret and one optional override.

## Non-goals

We do not compete with Jupiter or Kraken on trading. We show a portfolio and explain a mechanic that the other products hide.

## Fixed decisions

- Product name: xStocks on Solana. The repository folder stays `solmulti`.
- Static HTML, CSS and JavaScript frontend.
- Python serverless functions on Vercel as the data layer.
- Secrets live in Vercel environment variables.
- Data comes from CoinGecko RWA endpoints and Solana RPC.
- Nothing is stored on the server. The browser caches each response for 60 seconds.
