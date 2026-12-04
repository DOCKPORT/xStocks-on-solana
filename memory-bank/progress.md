# Progress — solmulti

Last updated: 2026-12-03

## What works

- Repository initialised on branch `master`. No commits yet.
- Two MCP servers answer for this workspace: `solana-mcp` and `coingecko-docs`.
- The `solana-dev` skill sits in the project at version 2.8.0.
- The multiplier read path is proven by hand: mint account, extension list, `scaledUiAmountConfig`, active and pending values.
- The arithmetic is proven by hand with live mints.
- The CoinGecko RWA endpoint family is documented and mapped to our screens.
- The hackathon rules, tracks, deadline and submission fields are recorded.

## What is left

- No application code. No HTML, no CSS, no JavaScript, no Python.
- No deployment. No Vercel project. No environment variables set.
- No CoinGecko key in an environment. The key exists; the wiring does not.
- No demo video.
- No submission answers.
- No product name.
- No repository commit.

## Known issues

| Issue | Effect | Fix |
| --- | --- | --- |
| Node 18.19.1 | Blocks the `skills` CLI and some Solana tooling | Ignore during the hackathon window |
| Public RPC limits | 429 on `getTokenLargestAccounts`, 403 on `getProgramAccounts` | Avoid both methods. Every method we need works. |
| Vercel CLI absent | No local function runs | Install at first deploy |
| Two Cline settings copies | Only one is live | Edit `/home/dockport/.cline/data/settings/cline_mcp_settings.json` |

## Decision log

- **2026-12-03 — MCP scope.** Cline only. No `add-mcp`, no `mcp-remote`, no Node change.
- **2026-12-03 — CoinGecko.** Register the docs server now. Register the data server when the key arrives.
- **2026-12-03 — Toolchain.** Install nothing. The web app needs no Solana CLI, no Anchor and no Rust.
- **2026-12-03 — Build shape.** Static HTML, CSS and JavaScript plus Python functions on Vercel. Option A.
- **2026-12-03 — Secrets.** Vercel environment variables. No key in the repository, no key in the browser.
- **2026-12-03 — Tracks.** Consumer Apps primary. Trading and Financial Markets secondary.
- **2026-12-03 — Git index repaired.** The index file held zero bytes. It was removed and rebuilt with `git add -A`. Eighty-one entries now sit in the index. Six of them are memory bank files.
- **2026-12-03 — Ignore rules.** `.gitignore` covers Python caches, virtual environments, `.vercel`, `.env` files and OS noise. Skill copies stay tracked until the user decides otherwise.
- **2026-12-04 — One issuer.** Scope is xStocks by Backed, CoinGecko id `xstocks-ecosystem`. Every other issuer leaves the product.
- **2026-12-04 — Twenty assets.** The set is the top 20 xStocks by tokenized market cap. A curated allowlist file holds the symbols and mints. The build refreshes it from CoinGecko.
- **2026-12-04 — Keyless RWA.** The CoinGecko RWA endpoints answer on the public tier. The Pro key raises limits only, so no launch dependency exists.

## Status by area

| Area | State |
| --- | --- |
| Research | Done for the mechanic, the data sources and the event |
| Architecture | Decided, not built |
| Data layer | Not started |
| Frontend | Not started |
| Deployment | Not started |
| Submission | Not started |

## Next milestone

One working Python function that returns a live multiplier, then the asset list endpoint. Target: end of day two of the build window.
