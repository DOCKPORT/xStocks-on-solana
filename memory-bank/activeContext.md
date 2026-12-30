# Active Context — xStocks on Solana

Last updated: 2026-12-08

## Current focus

The wallet lookup is live. A pasted address travels to `/api/wallet`, the function reads the holdings through `modules/wallet_reader.py`, and the browser fills four columns of the portfolio table: ticker, raw balance, multiplied balance, current multiplier. The four market columns and the scheduled column carry a dash until their endpoints exist.

The next screen work is the totals: a headline value, the sector allocation chart, then the universe table.

## Recent changes, 2026-12-06

- **Wallet endpoint.** `api/wallet.py` answers `GET /api/wallet?address=…` with address, read time, tracked count, held count and one row per holding. Bad address returns 400, provider failure 502. Numbers travel as text, written in the `f` style, so a tiny balance reads `0.00000004` and not `4E-8`.
- **Market endpoint.** `api/market.py` answers `GET /api/market` with 121 price rows from one CoinGecko call. Each row holds price and 24-hour change as text. A ticker the provider does not cover is absent from the map.
- **Chain endpoint.** `api/chain.py` answers `GET /api/chain`, with an optional `?tickers=` list. It returns, per ticker, the decimals, the total scaled supply and the current multiplier. The pending step left the payload on 2026-12-09, because the table holds no scheduled column. A three-mint read takes about 0.3 s, a full read about 1 s.
- **Market cap in the table.** The browser multiplies the price by the total scaled supply and prints the result short: `$74.2M`, `$1.2B`. The figure belongs to the token, so every wallet sees the same one. The chain read follows the wallet, because it asks only for the held mints.
- **Prices in the table.** The form now starts both reads together. Rows carry the price and the 24-hour change, coloured green or red, with the sign kept in the text. A market failure leaves the balances in place, dashes in the two market columns and one line in the summary.
- **Weight by ticker.** The Portfolio exposure band holds a three-column grid. The first column lists each holding as a pill row, largest weight first, with the weight printed to one decimal. The other two columns wait for the sector and industry labels.
- **Local server.** `dev_server.py` serves the page and routes `/api/<name>` to `api/<name>.py`, which lets the browser run without the Vercel CLI. Every api module exposes `handle_get(path)`; the request handler and the dev server both call it.
- **Browser scripts.** `modules/ui/js/` holds `api.js` (fetch plus the 60-second tab cache), `portfolio.js` (the value of a holding and of the whole portfolio, plus the logo mark), `format.js` (amount, price, change, market cap, position and percent text, cut as text so no digit is lost), `render.js` (table rows and notices), `exposure.js` (the weight-by-ticker list) and `main.js` (form, busy state, empty state, error state).
- **Verified.** The market endpoint answers 121 rows in 0.6 s, and the four Hong Kong tickers are absent. The wallet endpoint answers 7 rows for `2VQucWV3…BYpF` in about 1.4 s. The chain endpoint answers 3 mints in 0.3 s and all 125 in about 1 s. Market caps read: AAPLx `$53.5M`, NVDAx `$74.2M`, SPYx `$70.0M`, STRCx `$46.3M`. A wallet with no tracked holdings answers `count: 0`. `abc` answers 400, a bad CoinGecko key answers 502.

## Recent changes, 2026-12-05

- **Pivot.** The product is now xStocks on Solana, a portfolio viewer. The portfolio is the main feature. The multiplier is a section, not the product.
- Built the UI shell: `index.html` at the root, five stylesheets in `modules/ui/css/` on the reference foundation. Hero lockup, pane, table and wallet panel exist with placeholder figures.
- Renamed the table heading to "Most traded tokenized stocks on" plus the Solana wordmark, at `--text-lg` in `--text-secondary`.

- Registered two MCP servers in the Cline settings file: `solana-mcp` and `coingecko-docs`. Backups sit beside the file.
- Installed the `solana-dev` skill, version 2.8.0, into `.agents/skills` and `.claude/skills`.
- Verified the core mechanic on mainnet. Token-2022 mints carry a `scaledUiAmountConfig` extension. Effective multipliers read: KOx 1.0265, SPYx 1.0075, QQQx 1.0035, VZx 1.0107, MOx 1.0110, STRCx 1.1108. TSLAx reads 1.
- Collected the hackathon rules. Deadline 2026-12-15, 23:59:59 UTC. Four tracks. Consumer Apps is the primary target.
- Decided the build shape: static frontend plus Python functions on Vercel, with secrets in Vercel environment variables.
- Wrote the memory bank.
- Repaired the git index. The file held zero bytes, so every git command failed. The index is rebuilt and 81 entries are staged.
- Added `.gitignore` for Python caches, `.venv`, `.vercel`, `.env` files and OS noise.
- Narrowed scope to one issuer: xStocks by Backed, CoinGecko id `xstocks-ecosystem`. The set is the highest-market-cap xStocks, under a rough "top 20" label. The market snapshot is recorded in `techContext.md`.
- Created `modules/tickers.py`. It hardcodes the tickers only. No fetching, no calls, no lookups in this module.
- Loaded 21 tickers into `TICKERS`, in the owner's order. The trailing `x` stays lowercase on every ticker. Import, duplicate check and casing check all pass.
- Settled the count. 21 stays. "Top 20" was a rough label, not a rule, so the list is not padded or trimmed to reach twenty.
- Added the Solana mint for every ticker. All 21 passed the RPC check: Token-2022 program, symbol matches the ticker, multiplier extension present, Backed as authority, 8 decimals.
- Chose the read path. The browser calls our own functions; each function reads its provider live; nothing is stored on the server; the browser caches each response for 60 seconds.
- Split the data into two providers. The chain provider reads Solana RPC and needs no key. The market provider reads CoinGecko with a key from the environment. The browser joins the two payloads on ticker; no server-side merge exists.
- Built `modules/chain_reader.py`. It reads all 21 mints in one batched request, prints a local table, and returns typed rows. Local run: about 440 ms.
- Built `modules/market_reader.py` and `modules/market_key.py`. The key file holds one raw string, stays out of git, and the environment variable wins over it. All 21 tickers matched real data in a pipeline check.
- Built `modules/wallet_reader.py` with a terminal prompt. It lists held xStocks, raw and multiplied. Balances come from one program-wide call after a burst of mint filters hit 429.
- Built the UI shell: `index.html` at the root, five stylesheets in `modules/ui/css/` on the reference foundation, placeholder figures in the table and the wallet panel.

## Recent changes, 2026-12-30

- **Demo API key.** The hackathon key expired, so `modules/market_key.py` now holds a free Demo key. `modules/market_reader.py` and `modules/tickers.py` switched to the Demo root URL and the `x-cg-demo-api-key` header. Verification: `python3 modules/market_reader.py` prints live prices, and `/api/market` answers 200 with 120 rows. `.env.example` and `README.md` name the Demo key. The Vercel variable `COINGECKO_API_KEY` must hold the same Demo key.

## Recent changes, 2026-12-08

- **Review pipeline.** `Pipeline/manage_pipeline.py` is a local dashboard. It scans `.py`, `.js`, `.css` and `.html` files, keeps one status per file in `Pipeline/pipeline_status.json`, and marks each file `PASSED` or `PENDING`. It skips `Pipeline/`, `data/`, `memory-bank/`, `logos/`, `lib/`, `.agents/`, `.claude/`, `.vercel/`, `__pycache__/` and `.git/`, and it keeps `modules/market_key.py` and `modules/demo_wallet.py` out. Git ignores `Pipeline/`. The first sync lists 24 files, all `PENDING`.
- **Demo wallet.** The address field accepts the word `demo` in any case. `/api/wallet` maps it to the demo wallet and answers `demo: true`, so the summary reads `Demo wallet. 7 of 125 tracked xStocks held.` The address comes from `DEMO_WALLET_ADDRESS`, then from the untracked `modules/demo_wallet.py`. No source at all returns 503 with a clear message. The placeholder now reads `Enter a Solana address, or type demo`.
- **Deploy files.** Three files exist for Vercel. `.vercelignore` keeps the local key, the dev server, the agent folders and the caches out of the upload, and it keeps `data/` and `modules/` in. `vercel.json` sets a 60 second `maxDuration` on the three routes. `.env.example` names the three variables with empty values.
- **Wallet cache header.** `/api/wallet` now answers `Cache-Control: private, max-age=30`, because one response names one address.
- **Override file.** The hardcoded `OVERRIDES` map left `modules/categories.py`. Its one row now sits in `data/category-overrides.json`, a committed map from ticker to sector and industry. The reader `load_overrides()` tolerates a missing file with one note, raises on a broken file, fills an empty industry from the sector, and prints a warning for a ticker that is not in the bank. A refresh of the 125 tickers reads identical before and after.
- **Unique module names.** No file in the project shares a name with another. `modules/chain.py` became `modules/chain_reader.py`, `modules/market.py` became `modules/market_reader.py`, and `modules/wallet.py` became `modules/wallet_reader.py`. The `api/` files keep their names, because the file name is the route. So every web address stays the same.
- **Checks.** Every module and every route compiles. `/api/chain` answers 200 for two tickers, `/api/market` answers 200 with 121 rows, and `/api/wallet` answers 200 for a valid address. Both terminal runners work under the new name: `python3 -m modules.chain_reader` and `python3 modules/chain_reader.py`.

## Next steps, in order

1. Add the totals block: total value and holdings count, then the sector allocation chart inside the existing "Portfolio exposure" band.
2. Settle the sector taxonomy: one label per ticker, because the bank holds no category field.
3. Create `vercel.json` and the local `.env.example`.
4. Record the demo video and write the two submission answers.

## Open decisions

- **Sector source.** Open, and it matters only at build time. CoinGecko may supply a category per asset, otherwise the app carries one label per ticker.
- **Product name.** xStocks on Solana. The repository folder stays `solmulti`. The hero h1 reads "xStocks on" plus the Solana logo, so the page states the name.
- **RPC provider.** Resolved. No key is needed. `SOLANA_RPC_URL` stays optional.
- **CoinGecko key transport.** Resolved. Header `x-cg-pro-api-key` against `https://pro-api.coingecko.com/api/v3/`.
- **Plan tier.** The Analyst plan must cover the RWA endpoints. Claim it and verify.
- **Token to mint mapping.** Resolved. The map lives in `modules/tickers.py` and every row is RPC-verified.

## Working preferences

- Plan before code. Confirm the approach on anything that touches the data model.
- Minimal, focused changes. No refactoring without a request.
- Strict typing in Python. Descriptive names in JavaScript.
- No test files or test harnesses in the source tree. Validate in a scratch folder.
- Git belongs to the user alone. The agent runs no command that changes the index or history: no `add`, no `commit`, no `restore`, no `reset`, no branch or remote change. Read-only git commands are fine.
- No screenshots for UI verification. Read the code and the responses.

## Learnings

- The public RPC endpoint serves this product without a key. Two methods fail: `getTokenLargestAccounts` and `getProgramAccounts`. We avoid both.
- The pending multiplier timestamp is the best explanation device. It shows the mechanic as a process, not a fact.
- Not every xStock carries a live multiplier. TSLAx reads exactly 1.0 with no scheduled step. The list must not imply uniform behaviour.
- CoinGecko holds a dedicated RWA API, not just coin endpoints. It maps assets to issuers and to on-chain addresses.
- Jupiter documentation states the rebase plainly, in one sentence. Our product supplies the missing visual layer.
- The multiplier extension holds two values. The RPC picks one by timestamp. Past timestamp means the new value wins. Future timestamp means the current value stays. Two mints proved both branches.
- The RPC already scales `getTokenSupply` and `uiAmountString`. Our own calculation must match it. That match is a cheap self-check on every request.
- STRCx carries an increase scheduled for 2026-12-05 01:30 UTC. A pending date in the near future is the strongest teaching asset the app has.
- The scheduled step landed during the build. STRCx moved from 1.1107874769543729 to 1.1111702431421877, and GOOGLx from 1.0023772500603487 to 1.0029181453141018, with no code change. The timestamp rule resolved both by itself. This is the clearest proof the mechanic works as described.
- The RWA endpoints answer without a key on the public tier. The key buys rate limits, not access. That removes a launch dependency.
- One issuer holds 128 assets. The 21 listed assets carry most of the market cap. The set mixes single stocks, ETFs and private companies, so the copy needs the asset kind.
- A decimal printed with `str` shows an exponent for small values: `4E-8`. Text formatters reject that shape, so the payload writes decimals with the `f` style.
- The same wallet read took 11.7 s once and 1.4 s on later calls. The slow read follows a cold provider, so the page needs a busy state that a reader can wait out.
