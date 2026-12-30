# xStocks on <img src="logos/solana_brand/solanaLogo.svg" alt="Solana" height="18" valign="middle">

Enter a Solana address and see its tokenized-stock portfolio: every xStock
it holds, the multiplied balance and the dollar value.

**Live app:** https://xstocks-on-solana.vercel.app — type `demo` in the address
field to open a demo wallet.

**Video demo:** https://www.youtube.com/watch?v=v5R11IdYmoA 

**Hackathon entry.** Built for the Long Tail hackathon by CoinGecko API and
Superteam, Consumer Apps track. The CoinGecko API supplies prices and asset
categories. Solana supplies balances, multipliers and token supply.

## What you get

- The xStocks the wallet holds, with price, market cap and dollar value.
- The raw balance, the multiplied balance and the current multiplier.
- The portfolio total, beside the table heading.
- Three allocation charts: by ticker, by sector and by industry.

## The idea

Buy a tokenized stock on Solana and one question follows: how do I get the
dividend?

No cash lands in the wallet. When a corporate action happens, the issuer
raises a multiplier on the token mint. The token count stays the same, and the
claim on the underlying grows.

A holder of 4.67 STRCx at a multiplier of 1.11117 owns 5.19 STRCx of exposure.

This app reads that multiplier live, so the answer sits on screen: the raw
balance, the multiplied balance and what the holding is worth now.

## Run it locally

No packages and no build step. Python 3.10 or later is the only requirement.

```bash
git clone https://github.com/DOCKPORT/xStocks-on-solana
cd xStocks-on-solana
python3 dev_server.py
```

Open `http://127.0.0.1:8000`. If that port is busy, pass another one:
`python3 dev_server.py 8080`.

**Balances, multipliers and the charts work at once.** The public Solana RPC
needs no key.

**Prices need a CoinGecko Demo API key.** Export it before the run:

```bash
export COINGECKO_API_KEY=your_key_here
```

Or create `modules/market_key.py` with one line, `COINGECKO_API_KEY = "your_key"`.
Git ignores that file, so a fresh clone does not carry it. Without a key the market
route answers 502, the price columns show a dash, and the summary says prices are
unavailable. Every other figure still loads.

**The word `demo`** reads one demo wallet. Set `DEMO_WALLET_ADDRESS`, or create
`modules/demo_wallet.py` with one line, `DEMO_WALLET_ADDRESS = "your_address"`.
Git ignores that file too. Without either, `demo` answers 503.

`.env.example` lists every variable name.

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | HTML, CSS and vanilla JavaScript. No framework and no build step. |
| Charts | Built from plain elements and CSS. No chart library. |
| Backend | Three Python functions, deployed on Vercel. |
| Data | Three committed JSON files, refreshed on demand. |
| Host | Vercel, with static files and functions in one project. |

## Data sources

| Source | What it gives | Key |
| --- | --- | --- |
| Solana RPC | Mint accounts, token balances, multipliers and supply | none |
| CoinGecko API | Prices, 24 hour change and the issuer asset list | required |
| xStocks-Terminal asset list | Sector and industry per ticker | none |
| Backed metadata server | Token names and logos | none |

The ticker bank and the category bank are committed JSON. Run
`python3 modules/tickers.py` or `python3 modules/categories.py` to rebuild them.
The CoinGecko key stays on the server and never reaches the browser.

## Credits

Data comes from Solana RPC, CoinGecko and the xStocks-Terminal asset list. Token
marks belong to their issuers. Figures are read live and are not investment
advice.
