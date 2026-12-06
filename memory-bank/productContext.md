# Product Context — Multipliers on Solana

## Why this exists

Tokenized equities reached Solana in size. The dividend story stays invisible.

We cover one issuer: xStocks by Backed. That issuer runs about 128 assets on Solana, from Nvidia to Coca-Cola. Narrow scope buys depth. A curated short list explains better than the full catalogue.

A holder sees 10.0 TSLAx in a wallet. The issuer site shows the same 10.0. Nobody shows the 1.02 multiplier that turns 10.0 into 10.2.

The gap is not technical. It is presentational. The chain holds the answer inside a Token-2022 extension. No consumer product exposes it in plain language.

## Who uses it

- **Curious newcomer.** Heard about tokenized stocks. Wants to know how dividends work before he buys. Needs the explanation, not the table.
- **Existing holder.** Owns xStocks across two wallets. Wants proof that the multiplier reached him. Needs the wallet view.
- **Researcher or writer.** Needs a stable, citable multiplier per asset, plus a history.
- **Hackathon judge.** Gives the app ninety seconds. Needs one clear insight, fast.

## Central narrative

Three sentences carry the product:

1. The issuer collects the dividend.
2. The issuer buys more of the underlying, then raises the multiplier on the mint.
3. Your token count stays the same. Your claim on the underlying grows.

Every screen repeats this idea in a smaller form.

## Primary flows

### Flow 1 — Learn

Landing page. A hero with one live asset and a large multiplier. A short explainer block. A scroll into the asset table.

### Flow 2 — Browse

Asset table, sorted by market cap. Columns: asset, issuer, price, market cap, multiplier, multiplier change, next change date.

### Flow 3 — Inspect

Asset detail page. Big multiplier. Raw supply. Effective supply. Multiplier history chart. Issuer link. The three sentences again.

### Flow 4 — Verify a wallet

Address input. For each supported asset in that wallet: symbol, raw amount, multiplier, effective amount, difference. A total row. An empty state when the wallet holds none.

## UX goals

- One idea per screen. The multiplier is always the largest number.
- Show the arithmetic. No hidden math.
- Numbers carry labels. No bare values.
- Mobile first. Judges open links on phones.
- No wallet connection. Address paste only.

## Content rules

- The product is informative. It explains a mechanic. It gives no advice on buying, selling or holding.
- Plain language. Define a term on the same screen that uses it.
- State the source under each figure: CoinGecko or Solana RPC, with a timestamp.
- Separate the active multiplier from a pending one.
- Never claim a cash dividend payment. The product shows a multiplier.

## Issuer scope

One issuer, fixed. xStocks by Backed Assets. The brand on screen is xStocks. The issuer page names Backed.

The set holds 21 tickers, chosen by the owner. Membership lives in `modules/tickers.py`. CoinGecko supplies the market data, not the membership. A hand-picked list stays stable through a demo, while an automatic ranking shifts by the hour.

The count is loose. "Top 20" is a label for the idea, not a limit on the list. Copy must never promise an exact number.

Assets differ. Some pay no dividend and hold a multiplier of 1. Some carry a dated increase. The copy must cover both cases without apology.

## Competitive frame

Jupiter lists xStocks as collateral and documents the rebase in one sentence. Kraken sells xStocks with a legal disclosure. We build the missing visual layer. That difference answers "why this project".

## Tone

Calm, factual and specific. Financial text must not read like marketing.

## Accessibility and reach

- Readable at 360 pixels wide.
- Keyboard access for the address form.
- Contrast ratio at level AA in both themes.
- No blocking spinner over five seconds. Show a cached value with its timestamp instead.
