# Progress — xStocks on Solana

Last updated: 2026-12-08

## What works

- Repository initialised on branch `master`. No commits yet.
- Two MCP servers answer for this workspace: `solana-mcp` and `coingecko-docs`.
- The `solana-dev` skill sits in the project at version 2.8.0.
- The multiplier read path is proven by hand: mint account, extension list, `scaledUiAmountConfig`, active and pending values.
- The arithmetic is proven by hand with live mints.
- The CoinGecko RWA endpoint family is documented and mapped to our screens.
- The hackathon rules, tracks, deadline and submission fields are recorded.
- `logos/` holds `<ticker>.png`. 124 files, about 2.7 MB: the 21 originals plus 103 copied from the reference folder. Every file matches a bank ticker, and only `ANTx` has no file anywhere, so its cell draws a two-letter box. All 124 answer 200 over HTTP.
- The UI shell exists. `index.html` at the root holds the hero, whose h1 reads "xStocks on" followed by the Solana logo, then the wallet panel, then the table headed "xStocks tickers in portfolio", then a solid footer. No top bar exists. Placeholder figures wait for the scripts. Five stylesheets in `modules/ui/css/` follow the reference foundation: tokens, reset, dot field, components, narrow screen. Served locally, every path answers 200 and the markup validates with no unclosed tag. The table carries eight columns: ticker with its logo, price, 24h, market cap, current multiplier, raw balance, multiplied balance, position value. Market cap is price times total scaled supply, and rows sort by position value. On a phone the price and market-cap columns step out, and the balances and multipliers stay. Both blocks, the table and the wallet panel, sit on a quiet purple board: a 7 percent accent wash with a 30 percent accent line, plus a matching tint on the pinned table header.
- `modules/tickers.py` holds the bank reader and the refresher. The bank is `data/xstocks.json`, a ticker-to-mint map with 125 rows. Reading it takes no network. Running the file rebuilds it from CoinGecko and prints new, dropped and changed counts.
- `modules/chain_reader.py` reads Solana RPC and returns typed rows: decimals, raw supply, active multiplier, pending multiplier and date, effective multiplier and scaled supply. It batches 100 mints per call, so the bank of 125 costs two calls and about one second. It runs three ways: the editor Run button, `python3 modules/chain_reader.py`, or `./modules/chain_reader.py`.
- `modules/market_reader.py` reads CoinGecko and returns price and 24-hour change per ticker. It maps a CoinGecko symbol to our ticker by stripping the trailing `x`. That mapping holds for most tickers, but not for the four Hong Kong names, whose token symbols abbreviate the company, for example `TCENTx` against the RWA symbol `700.hk`. Those rows carry no price. The key comes from the environment, then from the git-ignored `modules/market_key.py`.
- `modules/wallet_reader.py` takes a Solana address and returns the supported assets it holds: exact token amount, multiplier, multiplied amount. The base-unit integer stays in the data for the future JSON payload, while the printout shows the token figure, so 467438583 base units print as 4.67438583. It validates base58 and 32 bytes locally, reads balances in one program-wide call, and says nothing about assets the wallet does not hold. A heavy wallet took about 1.8 s. A repeat read took 11.7 s on a cold provider and 1.4 s when warm.
- `api/wallet.py` answers `GET /api/wallet?address=…`. The payload holds address, read time, tracked count, held count and one row per holding with ticker, mint, decimals, raw amount, amount, multiplied amount and multiplier. Decimals travel as text through the `f` style, so no digit is lost and no exponent appears. A bad address returns 400, a provider failure returns 502.
- `api/market.py` answers `GET /api/market` with 121 price rows from one CoinGecko call, in about 0.6 s. Each row holds price and 24-hour change as text. The four Hong Kong tickers have no row, because their token symbol does not match the market symbol. A failure returns 502.
- `api/chain.py` answers `GET /api/chain`, and takes an optional ticker list. It returns the decimals, the total scaled supply, the effective multiplier and the pending step per ticker. A three-mint read takes about 0.3 s, all 125 about 1 s, because `chain.py` batches 100 mints per call.
- The position value column is the multiplied balance times the price, computed in the browser. A holding under one cent prints `$0.00`, the same shape as every other figure in the column.
- The market cap column is price times total scaled supply, computed in the browser and printed short: `$74.2M`. The browser asks the chain endpoint only for the held mints, after the wallet answers.
- The browser starts both reads at once when the form is submitted. The market answer is the same for every wallet, so the 60-second tab cache serves the second lookup at no cost.
- `dev_server.py` serves the page and routes `/api/<name>` to `api/<name>.py`. Each api module exposes `handle_get(path)` for that server and a `handler` class for Vercel. Run it: `python3 dev_server.py`, then open port 8000.
- Browser scripts in `modules/ui/js/`: `api.js` reads an endpoint and keeps the body in the tab for 60 seconds, `format.js` cuts amounts and multipliers as text, `render.js` builds the rows and the notices, `main.js` owns the form, the busy state and the error state. Loaded as one module from `index.html`.

## What is left

- No totals block and no allocation chart.
- No deployment. No Vercel project. No environment variables set.
- No CoinGecko key in an environment. The key exists; the wiring does not.
- No demo video.
- No submission answers.
- No repository commit.

## Known issues

| Issue | Effect | Fix |
| --- | --- | --- |
| Node 18.19.1 | Blocks the `skills` CLI and some Solana tooling | Ignore during the hackathon window |
| Public RPC limits | 429 on `getTokenLargestAccounts`, 403 on `getProgramAccounts` | Avoid both methods. Every method we need works. |
| Vercel CLI absent | No local function runs through Vercel | Use `dev_server.py` locally. Install the CLI at first deploy |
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
- **2026-12-04 — Registry module.** `modules/tickers.py` is the one source of truth for tickers. Shared code lives in `modules/`. The `/api` folder holds route handlers only. The asset module carries no fetching, no calls and no lookups.
- **2026-12-04 — Product name.** The official name is Multipliers on Solana. The repository folder stays `solmulti`. Code, docs and the submission use the official name.
- **2026-12-04 — Tickers loaded.** `TICKERS` holds 21 xStock symbols in the owner's order, with a lowercase trailing `x`. Membership lives in code, not in a query. CoinGecko supplies market data only.
- **2026-12-04 — Loose count.** "Top 20" is a rough label. The list holds 21 and stays as supplied. No code enforces a count, and no copy promises one.
- **2026-12-04 — Mints added.** All 21 tickers now map to a Solana mint in `modules/tickers.py`. An external token list supplied the seed once; the Solana RPC supplied the proof. Each account is Token-2022, carries the matching symbol, holds the multiplier extension and names Backed as authority.
- **2026-12-04 — Module renamed.** `modules/assets.py` became `modules/tickers.py`. The table keeps the names `ASSETS` and `TICKERS`.
- **2026-12-04 — Live reads, no storage.** Every figure comes from CoinGecko and Solana RPC at request time. No database and no snapshot file exist. One `getMultipleAccounts` call covers all 21 mints. The browser caches each response for 60 seconds and prints the read time.
- **2026-12-04 — Two providers.** Chain and market run as separate modules with separate endpoints. No server-side merge, and no module imports the other. The CoinGecko key comes from a local `.env` in development and from Vercel environment variables in production. The key never enters git.
- **2026-12-04 — Chain module built.** `modules/chain_reader.py` reads all 21 mints in one `getMultipleAccounts` call. It computes the effective multiplier from the pending timestamp, prints a local table, and returns None for a missing account instead of failing the batch.
- **2026-12-05 — Chain module polished.** Added a shebang, the execute bit and a dual import, so the file runs from the editor button, from a direct path and from `-m`. The table prints supply in whole tokens with separators.
- **2026-12-05 — Market module built.** `modules/market_reader.py` reads the CoinGecko issuer markets endpoint and keeps only our tickers. Market cap is left out by design; we compute it as price times scaled supply. The key lives in `modules/market_key.py`, which `.gitignore` excludes, with the environment variable taking precedence.
- **2026-12-05 — No refactor.** `modules/chain_reader.py` stays as written. The length comes from documentation and strict typing, not from shared logic.
- **2026-12-05 — Wallet module built.** `modules/wallet_reader.py` inspects one address and lists held xStocks only. The balances come from one program-wide `getTokenAccountsByOwner` call, because 21 mint-filtered calls hit 429 on the public endpoint. Verified against the RPC's own `uiAmountString`: our multiplied balance matched the sum of the chain's scaled amounts to the last digit.
- **2026-12-05 — UI foundation.** `index.html` at the root, stylesheets under `modules/ui/css/`, reusing the reference foundation: grey ramp, Solana accents, Chivo and Geist Mono, 4px radii, the masked dot field. The component sheet and the narrow rules are written for this product, not copied.
- **2026-12-05 — Scope trim.** The headline multiplier card left the page. The screen holds the table and the wallet check only, and the table heading reads "Tokenized stocks on Solana". The card and metric rules left both stylesheets with it.
- **2026-12-05 — Hero lockup.** The h1 reads "Multipliers on" plus `logos/solana_brand/solanaLogo.svg`, sized in em so it tracks the fluid heading. The image alt text keeps the accessible name as the full product name.
- **2026-12-05 — Hero copy.** The h1 reads "xStocks on" plus the Solana logo. The lede, in the owner's words: view the tokenized equity exposure of your Solana wallet, every asset from xStocks, then holdings, sector allocation and the multipliers on paste. Three sentences.
- **2026-12-05 — Hero pane.** The h1 and the lede sit together in `.hero__box`, centred, with a 1px line and a translucent fill at 60 percent. No frost layer and no backdrop filter remain; the dot field shows faintly behind the text. Stylesheet token: `v=13`.
- **2026-12-05 — Section heading.** The table heading is plain text: "xStocks tickers in portfolio". The Solana wordmark left the heading with it, and its rule left the stylesheet. The heading keeps `--text-lg` in `--text-secondary`. Stylesheet token: `v=19`.
- **2026-12-05 — Pivot.** The product is now xStocks on Solana, a portfolio viewer. The portfolio becomes the first screen: address input, holdings, value per asset, total value, sector allocation. The universe table and the multiplier move down one level. The data layer does not change: chain, market and wallet already return what the portfolio needs.
- **2026-12-05 — Page order.** The wallet panel moved above the universe table, so the first block after the hero is the address field. The panel title reads "Look up a wallet", the hint paragraph is gone, and the title holds the spacing that the hint used to fill.
- **2026-12-05 — Bank of every xStocks token.** The hand-typed list of 21 became a refreshable bank of 125: every xStocks asset that CoinGecko lists for the issuer and that carries a Solana token. The token is chosen by `issuer_details.name` equal to `xStocks`, which separates it from Ondo, Backpack and Securitize tokens for the same share. The ticker is the token's own symbol, so Tencent is `TCENTx`, not a name built from `700.hk`. Three assets stay out: two London-listed iShares Treasury ETFs and the Tencent ADR, none of which has a Solana token. Verified: `modules/chain_reader.py` reads all 125 in about a second, zero unavailable.

- **2026-12-06 — Wallet lookup wired.** The address field reaches `modules/wallet_reader.py` through `api/wallet.py`, and the answer fills the table. The ticker cell shows the symbol alone, because the bank holds no company name. A line below the form reports the count, and no read time: the clock changed nothing a reader acts on.
- **2026-12-06 — Exposure section.** A fourth band sits below the table, headed "Portfolio exposure". The board holds a three-column grid: By ticker, By sector, By industry. The last two carry a placeholder line. No style rule was added for the band itself: the band, heading and board classes already exist.
- **2026-12-06 — Multiplier tooltip.** The `Current multiplier` header now carries a dotted underline and a short explanation in the issuer's own words: corporate actions such as dividends and stock splits reach the balance through an onchain rebasing mechanism, and no action is required. The wording comes from the xStocks docs page, so the tip matches how the issuer describes the mechanism. The tip is a page level box, not a child of the table, because the table clips anything that leaves its own box. `tooltip.js` wires every `data-tip` element for hover and for focus, so a keyboard reader reaches the same words. One node serves all hints, and its position clamps inside the viewport.
- **2026-12-06 — Rows fade in.** A table row and a chart row each ease from clear to solid over `--duration-slow`, so a new lookup replaces the old figures without a jump. The fade needs no script: the renderer rebuilds every row, so the animation runs on each insertion. A reader who asks for less motion sees the rows appear at once, because the theme cuts every duration to zero.
- **2026-12-06 — Window name and tab mark.** The title reads `xStocks on Solana`, in place of the older product name. The description now states the portfolio view rather than the multiplier alone. The tab carries `logos/solana_brand/solanaLogoMark.svg`.
- **2026-12-06 — Footer.** The closing sentence left the footer. The band now centres a GitHub mark at 26px, which opens the repository in a new tab, beside a `vX.Y.Z` label at `--text-sm`. The number lives in `modules/ui/js/version.js` alone, so a release bump touches one line and the label cannot drift from the code.
- **2026-12-06 — Readme.** `README.md` at the root states what the page does, the multiplier idea in two sentences, a tech stack table, a data source table, and the hackathon entry: Long Tail by CoinGecko API and Superteam, Consumer Apps track. The title carries the Solana wordmark at 18px. No install steps and no endpoint list, so a judge reaches the idea in one screen.
- **2026-12-06 — Portfolio value in the heading.** The table heading now carries the total: `xStocks tickers in portfolio — Portfolio value: $4,053.39`. The figure is the sum of the position values, read from the same `totalValue` helper the charts use, so the heading, the rows and the charts cannot disagree. It starts at `$0.00`, updates after a lookup, and returns to `$0.00` when a lookup fails. The em dash comes from the stylesheet, so the markup stays plain.
- **2026-12-06 — Sector and industry charts.** The two waiting panes became live charts. `modules/categories.py` builds `data/xstocks-categories.json`: 125 rows of ticker, sector and industry, taken from the upstream xStocks-Terminal asset list and matched on the exact symbol. One renderer in `exposure.js` now draws all three charts, because all three are the same shape: a label and a share. The ticker chart draws the mark, the other two draw the label alone. All three divide by the same portfolio total, so a share means the same money in every chart. Live sector split: ETF 62.87 percent, Technology 34.90, Industrials 2.23. Live industry split: ETF 62.87, Semiconductor Design 13.99, Analytics and BI 11.35, Digital Advertising 9.56, Space 2.23.
- **2026-12-06 — Categories from upstream.** Three rules cover every edge: a fund takes `ETF` for both fields, an empty industry takes the sector name, and an unknown ticker takes the manual value or `Unclassified`. `ANTx` sits in the manual table, because the upstream file stops at 1,405 symbols and lacks it. Its mint metadata names it `Anthropic xStock`, so it reads Technology and Artificial Intelligence. That same read supplied the missing logo, so `logos/` now holds all 125.
- **2026-12-06 — Pill rows and ramp.** The weight rows are rounded rectangles of 8px, one per line, with the logo, the ticker and the figure in full white. The row fill takes `--bg-page`, the darkest grey, so the row sits below the board it rests on. The border of each row takes one step of a green to red ramp at 60 percent strength, spaced by row rather than by figure: the top row is red, the bottom row is green, and the rows between share the distance evenly. A smooth ramp therefore shows whatever the weights are, and a single holding takes the middle yellow. The script mixes the colour, because a CSS `border-image` would destroy the rounded edge.
- **2026-12-06 — Weight by ticker.** The first chart is live. Each holding takes a row of its own: 20px mark, ticker, weight at the far end, largest first. Each row border carries a green to red ramp, so the largest weight reads red and the smallest reads green, with yellow between them. The weight is the position value over the portfolio total, printed to two decimals, so the column adds to 100 percent. A wallet with no priced holding reads `No priced holdings to weigh yet.` The value maths moved to `portfolio.js`, so the table and the chart read one function and cannot disagree.
- **2026-12-06 — Tighter bands.** The three blocks sit close together, so the table reaches the screen sooner. A band now takes 1rem below and 0.75rem above, in place of 3rem and 1rem. The gap under the hero card fell from 48px to 28px, and the gap above the table heading from 64px to 28px. The heading also sits 1rem from its table, in place of 1.5rem. The page top keeps 2rem. The dead `.hero` padding rule left `style.css`, because the band rule already won the cascade.
- **2026-12-06 — Logos in the ticker cell.** Each row draws its logo beside the ticker. The image takes 24px on a wide screen and 20px on a phone, loads lazily, and an empty `alt` keeps it out of the reading order because the ticker follows as text. A missing file swaps in a two-letter box of the same size, so the names stay aligned.
- **2026-12-06 — Summary line.** The summary reads `7 of 125 tracked xStocks held.` The read time left it, and `format.js` no longer carries a clock helper. The line also takes a full gap below the form, and an empty box takes no room at all.
- **2026-12-06 — Prices in the table.** The form asks `/api/wallet` and `/api/market` at the same moment. The wallet decides which rows exist, the market supplies price and 24-hour change for those rows, and the two meet by ticker in the browser. A market failure leaves the balances visible and adds one line to the summary, because a balance without a price still has value to the reader.
- **2026-12-06 — Market cap column.** The market cap is the price times the total scaled supply. The chain endpoint supplies the supply, the market endpoint supplies the price, and the browser multiplies them. The scaled supply is the one the chain applies, so a token whose multiplier sits above 1 reports the larger true supply. The figure belongs to the token, not to the holder. The browser asks only for the held mints, so the repeat of the mint read that the wallet function already performs stays small.
- **2026-12-06 — Rows sorted by value.** The table now orders rows by position value, largest first, so the biggest holding owns the top of the list. A row with no price has no value, so it drops below every priced row and falls back to ticker order. Equal values also fall back to ticker order, so a refresh never reshuffles two rows at random.
- **2026-12-06 — Position value column.** The row now closes with the holder's own figure: multiplied balance times the price. Live rows: NVDAx `$567.02`, SPYx `$1,554.94`, STRCx `$460.24`, and AAPLx `$0.00` for 4 base units, which is the same shape as every other figure. A second header divider sits before it, so the three balance columns group and the value closes the row.
- **2026-12-06 — Scheduled column removed.** The table reports the multiplier the chain applies now, so the scheduled column left the markup, the renderer and the stylesheet. The current multiplier also moved left, beside the market cap, so the two market figures sit together and the two balance columns close the row. One header divider remains, before the raw balance, so the market block reads as one group with the multiplier.
- **2026-12-06 — Direction marks.** The 24-hour change carries an arrow, not a sign, so the figure reads without colour: `↑4.15%` and `↓1.85%`. A fall takes a new red token, `--price-down`, because the theme magenta reads as the accent and not as a loss. A zero change shows `0.00%` with no arrow and no colour.

- **2026-12-08 — Unique module names.** The provider files no longer share a name with the route files. `modules/chain.py` became `modules/chain_reader.py`, `modules/market.py` became `modules/market_reader.py`, and `modules/wallet.py` became `modules/wallet_reader.py`. The route files keep the route name, so every web address stays the same. Imports, docstrings, run commands and this memory bank use the new names. Verified: the project compiles, the three routes answer 200, and both terminal runners of the chain reader print the live table.

## Status by area

| Area | State |
| --- | --- |
| Research | Done for the mechanic, the data sources and the event |
| Architecture | Decided for the portfolio pivot. Providers unchanged |
| Data layer | Three modules run: chain, market, wallet |
| Frontend | Lookup wired. Eight columns fill, sorted by position value, largest first. Totals and chart wait |
| Deployment | Not started |
| Submission | Not started |

## Next milestone

The portfolio on screen: an address pasted into the page returns holdings, a total value and a sector chart from live data. Target: within two working sessions.
