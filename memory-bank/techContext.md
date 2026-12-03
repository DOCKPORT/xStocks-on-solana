# Tech Context — solmulti

## Machine

- Host: Linux Mint 22.3, GLIBC 2.39.
- Project path: `/home/dockport/DOCK-HQ/DEV/solmulti`.
- Node 18.19.1 from the system package. Below the 20.18 line that Solana tooling wants.
- Rust 1.100.1 with rustup.
- Python 3.12.3.
- `git`, `jq`, `curl`, `docker` present.
- Absent: Solana CLI, Anchor CLI, `avm`, Surfpool, `spl-token`, `fnm`, `nvm`.

Decision recorded 2026-12-03: no toolchain installs during the hackathon window. The web app needs none of them.

## Stack

- Frontend: HTML, CSS, vanilla JavaScript. No framework, no build step.
- Backend: Python serverless functions on Vercel, in `/api`.
- Dependencies: one HTTP client, declared in `requirements.txt`. Nothing else without a reason.
- Host: Vercel. Static output plus functions in one project.

## Vercel specifics

- Python files in `/api` act as file-based functions.
- Dependencies come from `requirements.txt` at the project root.
- The Python bundle must stay under 500 MB. Exclude tests and assets in `vercel.json`.
- Function duration and memory depend on the plan. Check the plan limits before a long crawl.
- Environment variables arrive as process environment values. Set them in Project Settings for Production, Preview and Development.

## Environment variables

| Name | Purpose | Notes |
| --- | --- | --- |
| `COINGECKO_API_KEY` | CoinGecko API key | Analyst plan from the hackathon. Server side only. |
| `SOLANA_RPC_URL` | RPC endpoint with a provider key | Server side only. Never sent to the browser. |

Open: whether the CoinGecko key travels as a header or a query parameter for the RWA endpoints. Confirm in the authentication page before the first call.

## Data sources

### CoinGecko RWA endpoints

| Endpoint | Use |
| --- | --- |
| `GET /rwas/list` | All supported real world assets with ID, name, symbol, type |
| `GET /rwas/markets` | Price, market cap, volume, market data per asset |
| `GET /rwas/{id}` | Metadata, tokens, platforms, tokenized market data |
| `GET /rwas/{id}/tickers` | Exchange tickers per asset |
| `GET /rwas/{id}/market_chart` | Historical price, market cap and volume |
| `GET /rwas/issuers/list` | Issuers with ID and name |
| `GET /rwas/issuers/{id}` | Issuer market data and tokens |

Notes from the documentation: `tokens[].platforms` holds the chain name and the contract address, which gives the Solana mint. Pass `tokens=true` to include it. Cache windows run at 30 seconds for markets and 30 seconds on the paid plan.

### Solana RPC

- `getAccountInfo` with `jsonParsed` on a mint: decimals, supply, extensions, metadata.
- `getTokenAccountsByOwner` with `jsonParsed` on the Token-2022 program: owner balances.
- Token-2022 program ID: `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb`.

## Verified on mainnet, 2026-12-03

Read with the public endpoint at `api.mainnet-beta.solana.com`.

| Symbol | Mint | Decimals | Multiplier |
| --- | --- | --- | --- |
| TSLAx | `XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB` | 8 | 1 |
| KOx | `XsaBXg8dU5cPM6ehmVctMkVqoiRG2ZjMo1cyBJ3AykQ` | — | 1.0225601246249238 |
| SPYx | `XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W` | — | 1.0057321559499792 |
| QQQx | `Xs8S1uUs1zvS2p7iwtsG3b6fkhpvmwz4GYU3gWAmWHZ` | — | 1.0027250296551051 |
| VZx | `Xs4VKGG8TTan8UN3mC1ufsDMamBtBLE4Ahfkyv2tfuy` | — | 1 |
| MOx | `XsztStxbbGZE63p8DyD8YCpzyWFJwwy2PNcyaf3cZz8` | — | 1 |

The extension carries a pending timestamp. KOx showed a future effective time, so a scheduled increase exists.

## Measured limits

- The public RPC endpoint answered 429 for `getTokenLargestAccounts` and 403 for `getProgramAccounts`. Use a provider key.
- Public RPC `uiAmount` does not include the multiplier. We compute it.
- Jupiter token search helped enumerate xStocks mints. Do not depend on it in production.

## Local commands

- Serve static files: any simple static server on the repository root.
- Run one function locally: the Vercel CLI dev server, once the CLI exists on this machine.
- The Vercel CLI is absent today. Install it when the first deploy needs it.

## Agent tooling on this machine

- Cline MCP servers registered: `solana-mcp` at `https://mcp.solana.com/mcp`, `coingecko-docs` at `https://docs.coingecko.com/mcp`.
- Skill `solana-dev` version 2.8.0 in `.agents/skills` and `.claude/skills`.
- Settings file: `/home/dockport/.cline/data/settings/cline_mcp_settings.json`.
