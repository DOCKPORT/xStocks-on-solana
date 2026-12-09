# System Patterns — xStocks on Solana

## Shape

Static frontend plus Python serverless functions. One repository on Vercel.

The browser never holds a secret. The browser never calls CoinGecko or the RPC provider directly. It calls our own endpoints, on our own domain.

## Storage rule

The application stores nothing on the server. No database, no snapshot file, no committed data dumps. Every figure is read live from CoinGecko and Solana RPC at request time.

The only cache lives in the browser, with a short time to live. A repeat visit inside that window skips the function and the network calls.

Each request costs one function start. The function starts, runs, answers and exits. Keep start-up cheap: standard library only for HTTP, no heavy imports.

## Component map

- **Static assets.** One page, `index.html`, at the project root. Stylesheets in `modules/ui/css/`. Served by the Vercel CDN.
- **Browser scripts.** `modules/ui/js/`, loaded as ES modules. One fetch helper with the cache, one formatter, one renderer per block.
- **Python functions.** Files in `/api`. Each file answers one route.
- **Shared module.** `modules/tickers.py` holds the asset table. Each provider adds its own module under `modules/`. Providers never import each other.
- **Config.** One secret and one optional override live in Vercel environment variables.

## Request flows

### Portfolio, the main flow

Three calls, joined in the browser.

1. Browser calls `GET /api/wallet?address=<base58>` for the holdings.
2. Browser calls `GET /api/market` for prices, and `GET /api/chain` for multipliers and supply. Both are shared with the universe table, so one page load fetches each once.
3. The wallet function validates the address and reads one `getTokenAccountsByOwner` call scoped to the Token-2022 program. It keeps accounts whose mint is in `ASSETS`, sums them per mint, and applies the effective multiplier.
4. The browser computes value per holding, the total, and the sector shares. Nothing is stored server side.
5. A holding with no price shows its token amounts and a dash for value. It still counts in the position list.

### Universe table

Two independent calls, joined in the browser.

1. Browser calls `GET /api/chain` for on-chain figures, and `GET /api/market` for market figures.
2. The chain function returns decimals, scaled supply and the active multiplier. The module still reads the pending values, but the payload sends no scheduled step.
3. The market function returns price and 24-hour change per ticker. Market cap stays out; the browser computes it as price times multiplied supply.
4. The browser joins the two payloads on ticker and renders.
5. The two payloads cache separately, each with its own timestamp.

There is no server-side join. The chain provider and the market provider never call each other, and neither module imports the other.

### Provider modules

- Chain provider: its own module, no key, standard library HTTP to the public RPC.
- Market provider: its own module, one key from the environment, standard library HTTP to CoinGecko.
- Each provider owns its endpoint, its error shape and its cache window. A failure in one leaves the other usable.

Scope rule: one issuer, and the curated list in `modules/tickers.py`. The list never mixes issuers. Runtime code reads the module. No route, template or script repeats the tickers.

### Asset detail

Out of scope for the build window. The universe table carries the per-asset figures.

## The multiplier read

Read path: `getAccountInfo` with `jsonParsed` encoding on the mint address.

The response holds `data.parsed.info.extensions`. The element with `extension` equal to `scaledUiAmountConfig` contains:

- `multiplier` — the active value.
- `newMultiplier` — the next value.
- `newMultiplierEffectiveTimestamp` — Unix seconds for the next value.

Rule, proven twice on mainnet:

- If `newMultiplierEffectiveTimestamp` lies in the past, the effective multiplier is `newMultiplier`.
- If that timestamp lies in the future, or equals zero, the effective multiplier is `multiplier`.
- A mint without the extension has a multiplier of 1.

The RPC applies this rule itself. `getTokenSupply` and account `uiAmountString` return scaled values. We repeat the calculation in our own code to show the arithmetic, and we compare the two numbers as a self-check.

## The arithmetic

- Raw amount comes from the token account `amount` field, in base units.
- Base units divide by 10 to the power of `decimals`.
- The result multiplies by the active multiplier.
- Supply follows the same rule: raw supply, then scaled supply.

Show both numbers on screen. The difference is the product.

## Portfolio

The portfolio is a browser-side join of three payloads: holdings, prices, and multipliers. The browser computes the value of each holding, the portfolio total, and how the value splits by sector. Details of the split and the chart wait for the build.

## Caching

- The browser holds the last response for 60 seconds. Store it in memory or `sessionStorage`, keyed by route.
- Requests inside the window serve the stored copy and touch neither function nor network.
- Send a short `Cache-Control` header from the function. Seconds, not minutes. The CDN must not hold a stale number longer than the browser does.
- Every response carries a `fetched_at` timestamp in UTC. The UI prints it next to the figures.
- A manual refresh control clears the stored copy and forces a read.

## Failure behavior

- CoinGecko failure: answer from the browser's stored copy, marked stale. When no copy exists, return market data as unavailable and keep the chain figures.
- RPC failure: serve market data, mark the multiplier as unavailable. Never invent a number.
- Invalid address: answer with a clear message and a 400 status.
- One failing asset must not break the list. Return the good rows and a count of failures.

## Security patterns

- Secrets stay server side. No key in HTML, JS or the repository.
- The CoinGecko key travels in a header, on the server only. A query string leaks it.
- If an RPC key is added later, the provider URL stays server side.
- Validate the address against base58 rules and the 32-byte length before any RPC call.
- Allow no arbitrary URL parameters through to upstream services.
- One address per request. No batch of addresses.

## Frontend patterns

- One `fetch` helper, one error surface, one loading state.
- Number formatting lives in one module: price, market cap, multiplier, token amount.
- The multiplier always renders with four decimals and a plus sign for a change.
- Server data shapes are the contract. The UI adapts to a shape. The shape does not adapt to the UI.

## Open architectural questions

- Sector labels: the source is undecided. CoinGecko may supply a category per asset, otherwise the app carries one label per ticker. Details wait for the build.
- Chart form: undecided. Bars are the working assumption.
- Whether to store a multiplier snapshot history. Deferred; the app shows the present position.
