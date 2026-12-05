# Project Brief — Multipliers on Solana

Created: 2026-12-03
Status: foundation document. It defines scope. Read it first.

## One-line pitch

See the real multiplier behind every tokenized stock on Solana, and see what your balance becomes after that multiplier applies.

## Problem

Tokenized stock holders ask one question: how do I get paid dividends?

The answer on Solana is not a cash payment. The issuer reinvests the dividend and raises a multiplier on the token mint. The wallet balance does not change. The displayed amount does. Few users understand this.

## Product answer

A single web app with three jobs:

1. List the xStocks in the registry, with price, market cap, volume and the current multiplier.
2. Explain the multiplier mechanic, with live numbers from real mints.
3. Show a wallet view: raw amount, applied multiplier, effective amount.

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
- The supplied set holds 21 tickers, in the owner's order. Membership lives in `modules/tickers.py`. The count is not a rule. "Top 20" is a rough label.
- Asset list with multiplier, price and market cap.
- Asset detail page with multiplier history and the pending change.
- Wallet lookup by Solana address.
- Explanation content that carries the whole narrative.
- Light and dark theme. Mobile first.

Out of scope:

- Every other issuer. CoinGecko lists about 35. We show one.
- Wallet connection. Read-only address input only.
- Trading, swaps, deposits.
- User accounts or a database.
- Issuer onboarding.

## Success criteria

- The multiplier on screen matches a direct RPC read.
- The wallet view shows the arithmetic in one glance.
- A first-time visitor understands the mechanic in under thirty seconds.
- A clean clone deploys to Vercel with one secret and one optional override.

## Non-goals

We do not compete with Jupiter or Kraken on trading. We explain a mechanic that they hide.

## Fixed decisions

- Product name: Multipliers on Solana. The repository folder stays `solmulti`.
- Static HTML, CSS and JavaScript frontend.
- Python serverless functions on Vercel as the data layer.
- Secrets live in Vercel environment variables.
- Data comes from CoinGecko RWA endpoints and Solana RPC.
