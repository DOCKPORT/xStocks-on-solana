# Active Context — xStocks on Solana

Last updated: 2026-12-05

## Current focus

The pivot. The app changed from a multiplier explainer to a portfolio viewer for xStocks holders. The wallet becomes the first screen: paste an address, see every tracked xStock held, its value, a total and a sector allocation chart. The universe table and the multiplier stay, one level down.

The data layer is ready for it. `modules/chain.py`, `modules/market.py` and `modules/wallet.py` all run and return the needed figures. The UI shell exists with placeholder figures. The browser scripts, the three API handlers and the portfolio layout are the work left.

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
- Built `modules/chain.py`. It reads all 21 mints in one batched request, prints a local table, and returns typed rows. Local run: about 440 ms.
- Built `modules/market.py` and `modules/market_key.py`. The key file holds one raw string, stays out of git, and the environment variable wins over it. All 21 tickers matched real data in a pipeline check.
- Built `modules/wallet.py` with a terminal prompt. It lists held xStocks, raw and multiplied. Balances come from one program-wide call after a burst of mint filters hit 429.
- Built the UI shell: `index.html` at the root, five stylesheets in `modules/ui/css/` on the reference foundation, placeholder figures in the table and the wallet panel.

## Next steps, in order

1. Restructure `index.html` around the portfolio: address field first, then total value, allocation chart, holdings rows, then the universe table.
2. Write the browser scripts in `modules/ui/js/`: fetch helper with the 60-second cache, formatter, portfolio renderer, chart renderer, table renderer.
3. Build `/api/chain`, `/api/market` and `/api/wallet`, thin handlers over the three modules.
4. Create `vercel.json` and the local `.env.example`.
5. Record the demo video and write the two submission answers.

## Open decisions

- **Sector source.** Open, and it matters only at build time. CoinGecko may supply a category per asset, otherwise the app carries one label per ticker.
- **Product name.** Changed to xStocks on Solana with the pivot. The repository folder stays `solmulti`. The hero h1 still reads "Multipliers on" plus the Solana logo and needs a rewrite.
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
