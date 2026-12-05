# System Patterns — Multipliers on Solana

## Shape

Static frontend plus Python serverless functions. One repository on Vercel.

The browser never holds a secret. The browser never calls CoinGecko or the RPC provider directly. It calls our own endpoints, on our own domain.

## Storage rule

The application stores nothing on the server. No database, no snapshot file, no committed data dumps. Every figure is read live from CoinGecko and Solana RPC at request time.

The only cache lives in the browser, with a short time to live. A repeat visit inside that window skips the function and the network calls.

Each request costs one function start. The function starts, runs, answers and exits. Keep start-up cheap: standard library only for HTTP, no heavy imports.

## Component map

- **Static assets.** `index.html`, `asset.html`, `wallet.html`, plus `assets/css` and `assets/js`. Served by the Vercel CDN.
- **Python functions.** Files in `/api`. Each file answers one route.
- **Shared module.** `modules/tickers.py` holds the asset table. Each provider adds its own module under `modules/`. The multiplier arithmetic lives in one small shared helper. Providers never import each other.
- **Config.** One secret and one optional override live in Vercel environment variables.

## Request flows

### Asset list

Two independent calls, joined in the browser.

1. Browser calls `GET /api/chain` for on-chain figures, and `GET /api/market` for market figures.
2. The chain function reads one `getMultipleAccounts` call covering every mint in `modules/tickers.py`. It returns decimals, raw supply, scaled supply, active multiplier, pending multiplier and the pending effective date.
3. The market function reads the CoinGecko RWA markets endpoint, keeps the rows whose symbol is in `TICKERS`, and returns price and 24-hour change. Market cap and volume stay out; we compute market cap from price and scaled supply.
4. The browser joins the two payloads on ticker and renders.
5. The two payloads cache separately, each with its own timestamp.

There is no server-side join. The chain provider and the market provider never call each other, and neither module imports the other.

### Provider modules

- Chain provider: its own module, no key, standard library HTTP to the public RPC.
- Market provider: its own module, one key from the environment, standard library HTTP to CoinGecko.
- Each provider owns its endpoint, its error shape and its cache window. A failure in one leaves the other usable.

Scope rule: one issuer, and the curated list in `modules/tickers.py`. The list never mixes issuers. Runtime code reads the module. No route, template or script repeats the tickers.

### Asset detail

1. Browser calls `GET /api/asset?id=<rwa-id>`.
2. Function returns metadata, market data, the multiplier block, supply figures and a history series.

### Wallet

1. Browser calls `GET /api/wallet?address=<base58>`.
2. Function validates the address and reads one `getTokenAccountsByOwner` call scoped to the Token-2022 program. It keeps accounts whose mint is in `ASSETS` and sums them per mint.
3. Function applies the multiplier per asset and returns raw and effective amounts.
4. Market value, if shown, comes from the separate market payload that the browser already holds.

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

- RPC provider choice is settled: the keyless public endpoint, with `SOLANA_RPC_URL` as an optional upgrade.
- Whether to store a multiplier snapshot history in a small store or compute it from CoinGecko chart data.
- Whether the wallet route needs a different RPC method for very large holders. The mint filter works today.
