# System Patterns — solmulti

## Shape

Static frontend plus Python serverless functions. One repository on Vercel.

The browser never holds a secret. The browser never calls CoinGecko or the RPC provider directly. It calls our own endpoints.

## Component map

- **Static assets.** `index.html`, `asset.html`, `wallet.html`, plus `assets/css` and `assets/js`. Served by the Vercel CDN.
- **Python functions.** Files in `/api`. Each file answers one route.
- **Shared Python module.** One module for the CoinGecko client, the RPC client, the multiplier math and the cache. Functions import it. Do not copy logic into each function.
- **Config.** Two secrets and one tunable set live in Vercel environment variables.

## Request flows

### Asset list

1. Browser calls `GET /api/assets`.
2. Function reads CoinGecko `/rwas/markets` for price, market cap and volume.
3. Function resolves the Solana mint for each asset from `/rwas/{id}?tokens=true`, then reads the mint account for the multiplier.
4. Function joins both sets on the mint address and returns one list.
5. Browser renders from a single JSON response.

### Asset detail

1. Browser calls `GET /api/asset?id=<rwa-id>`.
2. Function returns metadata, market data, the multiplier block, supply figures and a history series.

### Wallet

1. Browser calls `GET /api/wallet?address=<base58>`.
2. Function validates the address, reads owner token accounts for Token-2022, filters to supported mints.
3. Function applies the multiplier per asset and returns raw and effective amounts.

## The multiplier read

Read path: `getAccountInfo` with `jsonParsed` encoding on the mint address.

The response holds `data.parsed.info.extensions`. The element with `extension` equal to `scaledUiAmountConfig` contains:

- `multiplier` — the active value.
- `newMultiplier` — the next value.
- `newMultiplierEffectiveTimestamp` — Unix seconds for the next value.

Rule: if `newMultiplierEffectiveTimestamp` is in the past, treat `newMultiplier` as active. A mint without the extension has a multiplier of 1.

## The arithmetic

- Raw amount comes from the token account `amount` field, in base units.
- Base units divide by 10 to the power of `decimals`.
- The result multiplies by the active multiplier.
- Supply follows the same rule: raw supply, then scaled supply.

Show both numbers on screen. The difference is the product.

## Caching

- CoinGecko RWA data changes every 30 seconds on paid plans. Cache responses in memory for 30 seconds.
- Multiplier reads change rarely. Cache for 5 minutes.
- Send `Cache-Control` headers so the CDN holds results between invocations.
- Every response carries a `fetched_at` timestamp. The UI prints it.

## Failure behavior

- CoinGecko failure: serve the last cached payload with a stale marker.
- RPC failure: serve market data, mark the multiplier as unavailable. Never invent a number.
- Invalid address: answer with a clear message and a 400 status.
- One failing asset must not break the list. Return the good rows and a count of failures.

## Security patterns

- Secrets stay server side. No key in HTML, JS or the repository.
- The RPC provider URL contains a key. Never return it to the browser.
- Validate the address against base58 rules and the 32-byte length before any RPC call.
- Allow no arbitrary URL parameters through to upstream services.
- One address per request. No batch of addresses.

## Frontend patterns

- One `fetch` helper, one error surface, one loading state.
- Number formatting lives in one module: price, market cap, multiplier, token amount.
- The multiplier always renders with four decimals and a plus sign for a change.
- Server data shapes are the contract. The UI adapts to a shape. The shape does not adapt to the UI.

## Open architectural questions

- RPC provider choice is undecided. Recommendation: a provider with a free tier and Token-2022 support.
- Whether to store a multiplier snapshot history in a small store or compute it from CoinGecko chart data.
- Whether the wallet route needs a different RPC method for large holders.
