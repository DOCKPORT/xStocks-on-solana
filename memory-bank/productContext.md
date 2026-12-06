# Product Context — xStocks on Solana

## Why this exists

Tokenized equities reached Solana in size. The holder view stayed poor.

We cover one issuer: xStocks by Backed. That issuer runs about 128 assets on Solana, from Nvidia to Coca-Cola. The app tracks 21 of them, the most traded names.

A holder sees 10.0 TSLAx in a wallet. Worth what? Split how? With the dividend multiplier applied? No single screen answers those questions. Three data sources hold the pieces, and one of them is an on-chain extension that no wallet renders.

The gap is presentational, not technical. The chain holds balances and multipliers. A market API holds prices. The app joins them into one position view.

## Who uses it

- **xStocks holder.** Owns a few tokenized stocks across one or two wallets. Wants one number: what is this worth, and what do I hold. Pastes an address and reads the portfolio.
- **Curious newcomer.** Heard about tokenized stocks. Wants to see the universe and understand the dividend multiplier before buying.
- **Researcher or writer.** Needs a stable, citable multiplier and price per asset.
- **Hackathon judge.** Gives the app ninety seconds. Needs one clear insight, fast.

## Central narrative

Three sentences carry the product:

1. The issuer collects the dividend.
2. The issuer buys more of the underlying, then raises the multiplier on the mint.
3. Your token count stays the same. Your claim on the underlying grows.

Every screen repeats this idea in a smaller form.

## Primary flows

### Flow 1 — Portfolio

The first screen. An address field, and a short line that explains what the app does. A result shows:

- Total market value, the largest figure on the page.
- Allocation by sector, as a chart with named groups and their shares.
- One row per holding: ticker, raw balance, multiplied balance, price, value.
- An empty state when the wallet holds none of the tracked assets.

### Flow 2 — Universe

A table below the portfolio. Every tracked xStock with price, 24-hour change, market cap, current multiplier, scheduled multiplier and multiplied supply. This is where the multiplier mechanic shows itself.

### Flow 3 — Explain

A short block that states how the multiplier works, with live numbers. It supports Flow 2. It is no longer the whole product.

## UX goals

- The portfolio total is the largest number on the page.
- One row per asset, one line each. Raw and multiplied side by side.
- Charts carry labels. A share with no label is decoration.
- Mobile first. Judges open links on phones.
- No wallet connection. Address paste only.
- No stored history. The page shows the present position.

## Content rules

- The product is informative. It explains a mechanic. It gives no advice on buying, selling or holding.
- Plain language. Define a term on the same screen that uses it.
- State the source under each figure: CoinGecko or Solana RPC, with a timestamp.
- Separate the active multiplier from a pending one.
- Never claim a cash dividend payment. The product shows a multiplier.

## Issuer scope

One issuer, fixed. xStocks by Backed Assets. The brand on screen is xStocks. The issuer page names Backed.

The set holds 125 tickers. Membership is not hand-picked: it is every xStocks asset that CoinGecko lists for the issuer and that carries a Solana token. The list lives in `data/xstocks.json`, and `modules/tickers.py` rebuilds it from CoinGecko on demand. CoinGecko supplies the names and the addresses, so a gap in its coverage is a gap here.

The count is loose. "Top 20" is a label for the idea, not a limit on the list. Copy must never promise an exact number.

Assets differ. Some pay no dividend and hold a multiplier of 1. Some carry a dated increase. The copy must cover both cases without apology.

## Competitive frame

Jupiter lists xStocks as collateral and documents the rebase in one sentence. Kraken sells xStocks with a legal disclosure. Neither shows a portfolio of them. We build the missing holder view, and keep the multiplier visible inside it. That difference answers "why this project".

## Tone

Calm, factual and specific. Financial text must not read like marketing.

## Accessibility and reach

- Readable at 360 pixels wide.
- Keyboard access for the address form.
- Contrast ratio at level AA in both themes.
- No blocking spinner over five seconds. Show a cached value with its timestamp instead.
