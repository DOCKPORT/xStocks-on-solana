# Tech Context — xStocks on Solana

## Machine

- Host: Linux Mint 22.3, GLIBC 2.39.
- Project path: `/home/dockport/DOCK-HQ/DEV/solmulti`. The folder keeps its old name. The product name is xStocks on Solana.
- Node 18.19.1 from the system package. Below the 20.18 line that Solana tooling wants.
- Rust 1.100.1 with rustup.
- Python 3.12.3.
- `git`, `jq`, `curl`, `docker` present.
- Absent: Solana CLI, Anchor CLI, `avm`, Surfpool, `spl-token`, `fnm`, `nvm`.

Decision recorded 2026-12-03: no toolchain installs during the hackathon window. The web app needs none of them.

## Stack

- Frontend: HTML, CSS, vanilla JavaScript. No framework, no build step.
- Backend: Python serverless functions on Vercel, in `/api`. Each module exposes `handle_get(path)` and a `handler` class. `dev_server.py` at the root serves the page and routes `/api/<name>` to that function, so the browser runs without the Vercel CLI.
- Modules: `modules/tickers.py` holds the bank reader and the refresher, `modules/categories.py` holds the sector and industry bank in the same shape, `modules/chain_reader.py` reads Solana RPC, `modules/market_reader.py` reads CoinGecko, and `modules/wallet_reader.py` reads one wallet's holdings. The market key lives in `modules/market_key.py`, which git ignores.
- Bank: `data/xstocks.json` maps ticker to Solana mint, 125 rows, committed. It is read at import, so nothing fetches at request time. The refresher rebuilds it from the CoinGecko issuer list and keeps the token whose `issuer_details.name` is `xStocks`.
- Categories: `data/xstocks-categories.json` maps ticker to sector and industry, 125 rows, committed. The refresher reads the upstream asset list from the xStocks-Terminal repository, matches on the exact symbol, and applies three rules: a fund takes `ETF` for both fields, an empty industry takes the sector name, and an unknown ticker takes the value in the override file or `Unclassified`. The override file is `data/category-overrides.json`, a committed map in the same shape, and it holds `ANTx`, which the upstream file lacks. The override reads last, so a refresh never drops a manual value.
- Dependencies: none at first. The standard library `urllib` covers both the RPC and CoinGecko calls. A smaller bundle starts faster.
- Host: Vercel. Static output plus functions in one project.
- Logos: `/logos/` holds `<ticker>.png`. 125 files, all of the bank, about 2.7 MB. 124 came from the reference folder and `ANTx` came from the issuer metadata server.
- UI: `index.html` sits at the project root. Stylesheets live in `modules/ui/css/` and scripts in `modules/ui/js/`. Load order: `theme.css`, `base.css`, `dots.css`, `style.css`, then `mobile.css` under a 720px media condition. Each link carries a `?v=N` token for cache busting. `index.html` loads one module script, `main.js`, which imports the other three.
- Fonts: Chivo and Geist Mono from Google Fonts.
- Storage: none on the server. No database, no snapshot file. The browser caches each response for 60 seconds.

## Vercel specifics

- Python files in `/api` act as file-based functions.
- Dependencies come from `requirements.txt` at the project root.
- The Python bundle must stay under 500 MB. Exclude tests and assets in `vercel.json`.
- Function duration and memory depend on the plan. Check the plan limits before a long crawl.
- Environment variables arrive as process environment values. Set them in Project Settings for Production, Preview and Development.
- Measured against the Vercel documentation on 2026-12-08: a `handler` class is a supported entrypoint for a file in `/api`, and Python defaults to 3.12, which matches the local 3.12.3. Vercel bundles every project file into each function, so `modules/` and `data/` must stay in the deployment.
- Deployment files, written 2026-12-08:
  - `.vercelignore` excludes `modules/market_key.py`, `dev_server.py`, `lib/`, `memory-bank/`, `.agents/`, `.claude/`, `.env` files and Python caches. It never excludes `data/` or `modules/`.
  - `vercel.json` sets `maxDuration` 60 for `api/**/*.py`, as insurance in case Fluid compute is off.
  - `.env.example` lists `COINGECKO_API_KEY`, `SOLANA_RPC_URL` and `COINGECKO_API_BASE` with empty values.
  - No `requirements.txt` exists, because the code uses the standard library only. An empty file can confuse framework detection.
- The wallet route answers `Cache-Control: private, max-age=30`, because a wallet read names one address. The market and chain routes stay `public`.

## Environment variables

| Name | Purpose | Notes |
| --- | --- | --- |
| `COINGECKO_API_KEY` | CoinGecko Demo API key | Free plan. Replaced the expiring hackathon key on 2026-12-30. Server side only. |
| `SOLANA_RPC_URL` | Optional RPC override | The keyless public endpoint works. Set this only to raise limits. |
| `DEMO_WALLET_ADDRESS` | Optional demo wallet | The word `demo` in the address field reads it. The untracked `modules/demo_wallet.py` holds the same value for local runs. |

Key handling:

- The key never enters the repository. `.gitignore` excludes `.env`, `.env.*` and `modules/market_key.py`.
- `modules/demo_wallet.py` holds the demo address and git ignores it. `DEMO_WALLET_ADDRESS` wins over that file, so a production deploy needs only the variable.
- Order of resolution: `COINGECKO_API_KEY` from the environment first, then the local `modules/market_key.py`. An empty value counts as missing.
- `modules/market_key.py` holds one raw string and is created empty. Vercel never sees this file, so the environment variable wins in production.
- Local development: paste the key into that file, or export the variable in the shell. The Vercel CLI dev server loads `.env`.
- Production and preview: set the same variable name in Vercel Project Settings, for both environments.
- Read the value inside the request handler with `os.environ`, not at import time. A missing key then fails one request, not the whole bundle.
- A missing key must return a clear failure with a short message. Never fall back to the keyless tier by accident.
- Measured 2026-12-30: the app now uses the Demo API. A Demo key on `pro-api.coingecko.com` answers HTTP 400 with error code 10011, which asks for `api.coingecko.com`. The Demo key on `api.coingecko.com` with the `x-cg-demo-api-key` header returns the RWA rows.

CoinGecko authentication, Demo API, confirmed 2026-12-30:

- Base URL: `https://api.coingecko.com/api/v3/`.
- Header, recommended: `x-cg-demo-api-key`.
- Query parameter: `x_cg_demo_api_key`. Avoid it in production. It leaks through logs and browser history.
- The `/rwas/markets` and `/rwas/{id}` endpoints answer on the Demo plan. A live run on 2026-12-30 returned 120 priced tickers out of 125.
- Onchain endpoints keep the same scheme under `/onchain`.
- A Pro key needs `pro-api.coingecko.com` and `x-cg-pro-api-key` instead. Switch both values if the plan changes.

Solana RPC, measured 2026-12-03:

- No key is required for this app's chain provider. `getAccountInfo`, `getMultipleAccounts` and `getTokenAccountsByOwner` answer on `https://api.mainnet-beta.solana.com`.
- Twenty back-to-back `getAccountInfo` calls all returned 200.
- `getTokenLargestAccounts` answered 429 on every attempt.
- `getProgramAccounts` answered 403. The endpoint blocks that method.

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

### xStocks issuer scope

- Issuer id: `xstocks-ecosystem`. Name: xStocks. Parent: Backed Assets.
- Asset count on 2026-12-04: 128.
- The keyless public tier serves the RWA endpoints. Measured on 2026-12-04 against `https://api.coingecko.com/api/v3`: `/rwas/issuers/list` and `/rwas/markets?issuer=xstocks-ecosystem` both returned data. The Pro key raises limits only.
- Order and page: `order=market_cap_desc`, `per_page=250` to read the full issuer set before a filter.
- Membership is fixed in `modules/tickers.py`, not in a query. The 21 tickers are: NVDAx, STRCx, CRCLx, SPYx, QQQx, MSTRx, SPCXx, TSLAx, GOOGLx, INTCx, MUx, SNDKx, AAPLx, COINx, AMZNx, METAx, HOODx, MSFTx, AMDx, MCDx, KOx. The trailing x is the xStock suffix and stays lowercase.
- The table below is a market snapshot, not the membership. MCDx and KOx sit outside the top twenty by market cap.

Top 20 by tokenized market cap, read 2026-12-04:

| Rank | Symbol | Name | Market cap (USD) |
| --- | --- | --- | --- |
| 1 | nvda | Nvidia | 375,514,709 |
| 2 | crcl | Circle Internet Group | 276,537,739 |
| 3 | spcx | SpaceX | 256,562,851 |
| 4 | googl | Alphabet Class A | 204,461,034 |
| 5 | spy | SPDR S&P 500 ETF Trust | 201,197,866 |
| 6 | qqq | Invesco QQQ ETF | 154,331,800 |
| 7 | strc | Strategy PP Variable | 132,289,939 |
| 8 | mstr | Strategy | 128,041,255 |
| 9 | tsla | Tesla | 126,329,023 |
| 10 | mu | Micron Technology | 101,745,851 |
| 11 | ant | Anthropic | 85,676,574 |
| 12 | intc | Intel | 78,027,152 |
| 13 | sndk | SanDisk | 39,873,756 |
| 14 | meta | Meta Platforms | 38,745,535 |
| 15 | skhy | SK Hynix ADR | 38,340,205 |
| 16 | aapl | Apple | 37,276,803 |
| 17 | amzn | Amazon | 35,378,109 |
| 18 | tqqq | ProShares UltraPro QQQ | 32,880,036 |
| 19 | coin | Coinbase | 29,328,369 |
| 20 | slv | iShares Silver Trust | 26,001,289 |

The set mixes three kinds of asset: single stocks, ETFs, and private companies such as SpaceX and Anthropic. Copy must name the kind where it matters.

Open verification: the token-to-mint mapping. A probe of `/rwas/nvda?tokens=true` returned a null token list. Confirm the parameter and the response shape before the join. The Jupiter search route returns Solana mints for the same symbols and serves as a fallback.

### Solana RPC

- `getAccountInfo` with `jsonParsed` on a mint: decimals, supply, extensions, metadata.
- `getTokenAccountsByOwner` with `jsonParsed` on the Token-2022 program: owner balances.
- Token-2022 program ID: `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb`.

## Verified on mainnet, 2026-12-03

Read with the public endpoint at `api.mainnet-beta.solana.com`.

All 21 tickers now carry a verified mint in `modules/tickers.py`. The table below samples the multipliers, not the mapping. Multipliers move, so treat the module as the live source and this table as a dated sample.

One outlier, confirmed against `getTokenSupply`: SNDKx carries `newMultiplier` 8 with a past timestamp, so the chain applies a multiplier of 8. Raw supply 4,207,846,461,282 becomes 336,627.71690256 scaled. Our figure matches the RPC exactly.

| Symbol | Mint | Effective multiplier | Effective since |
| --- | --- | --- | --- |
| TSLAx | `XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB` | 1 | none |
| KOx | `XsaBXg8dU5cPM6ehmVctMkVqoiRG2ZjMo1cyBJ3AykQ` | 1.026514364839541 | 2026-12-01 01:30 UTC |
| SPYx | `XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W` | 1.007474126658766 | 2026-10-31 13:45 UTC |
| QQQx | `Xs8S1uUs1zvS2p7iwtsG3b6fkhpvmwz4GYU3gWAmWHZ` | 1.0034560758968376 | 2026-09-19 23:00 UTC |
| VZx | `Xs4VKGG8TTan8UN3mC1ufsDMamBtBLE4Ahfkyv2tfuy` | 1.0106850053937433 | 2026-10-13 00:30 UTC |
| MOx | `XsztStxbbGZE63p8DyD8YCpzyWFJwwy2PNcyaf3cZz8` | 1.011004107067 | 2026-09-15 00:30 UTC |
| STRCx | `Xs78JED6PFZxWc2wCEPspZW9kL3Se5J7L5TChKgsidH` | 1.1107874769543729 | earlier step, pending 1.1111702431421877 on 2026-12-05 01:30 UTC |

Decimals read 8 on every xStock checked so far. Read decimals per mint. Do not hardcode.

**Critical field rule.** Two branches, both proven on chain:

- Timestamp in the past: the effective value is `newMultiplier`.
- Timestamp in the future, or zero: the effective value is `multiplier`.

Proof one. KOx carries `multiplier` 1.0225601246249238 and `newMultiplier` 1.026514364839541 with a timestamp of 2026-12-01, in the past. `getTokenSupply` returned a scaled supply equal to raw times the larger value.

Proof two. STRCx carries `multiplier` 1.1107874769543729 and `newMultiplier` 1.1111702431421877 with a timestamp of 2026-12-05 01:30 UTC, in the future. `getTokenSupply` returned 521,980.30484058 for a raw value of 469,919.14805502. The ratio equals 1.1107874769543642, the smaller value.

Consequence for the product: the RPC already applies the correct multiplier. STRCx holds a scheduled increase two days from today. That pending date is the clearest live demonstration of the mechanic.

## Measured limits

- Keyless public RPC covers every method this app needs: account reads, batch reads and owner token accounts.
- `getTokenLargestAccounts` returns 429 and `getProgramAccounts` returns 403 on the public endpoint.
- Measured 2026-12-05: twenty-one back-to-back `getTokenAccountsByOwner` calls with a mint filter trigger 429 on the public endpoint. One call scoped to the Token-2022 program answers fine, even for a wallet with thousands of accounts.
- The RPC applies the effective multiplier to `uiAmountString` and to `getTokenSupply`. The value matched the `newMultiplier` field exactly on two mints.
- We still compute the multiplier, the scaled supply and the effective balance ourselves. The UI must show the arithmetic.
- Jupiter token search helped enumerate xStocks mints. Do not depend on it in production.

## Local commands

- Serve static files: any simple static server on the repository root.
- Run one function locally: the Vercel CLI dev server, once the CLI exists on this machine.
- The Vercel CLI is absent today. Install it when the first deploy needs it.

## Agent tooling on this machine

- Cline MCP servers registered: `solana-mcp` at `https://mcp.solana.com/mcp`, `coingecko-docs` at `https://docs.coingecko.com/mcp`.
- Skill `solana-dev` version 2.8.0 in `.agents/skills` and `.claude/skills`.
- Settings file: `/home/dockport/.cline/data/settings/cline_mcp_settings.json`.
