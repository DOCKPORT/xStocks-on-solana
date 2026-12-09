# xStocks on <img src="logos/solana_brand/solanaLogo.svg" alt="Solana" height="18" valign="middle">

Paste a Solana wallet address and see its tokenized-stock portfolio.

## What you get

- The xStocks the wallet holds, with price, market cap and dollar value.
- The raw balance, the multiplied balance and the current multiplier.
- The portfolio total, beside the table heading.
- Three allocation charts: by ticker, by sector and by industry.
- Type `demo` in the address field to read a demo wallet.

## The idea

xStocks state the rule plainly: corporate actions such as dividends, stock splits
and reverse splits are reflected through an onchain rebasing mechanism.

In practice the chain applies a multiplier to each balance. A holder of 4.67
STRCx at a multiplier of 1.11117 owns 5.19 STRCx of exposure.

So a balance is not a fixed number. This app reads the multiplier live and shows
what each holding is worth now.

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | HTML, CSS and vanilla JavaScript. No framework and no build step. |
| Charts | Built from plain elements and CSS. No chart library. |
| Backend | Three Python functions, deployed on Vercel. |
| Data | Two committed JSON files, refreshed on demand. |
| Host | Vercel, with static files and functions in one project. |

## Data sources

| Source | What it gives | Key |
| --- | --- | --- |
| Solana RPC | Mint accounts, token balances, multipliers and supply | none |
| CoinGecko API | Prices, 24 hour change and the issuer asset list | required |
| xStocks-Terminal asset list | Sector and industry per ticker | none |
| Backed metadata server | Token names and logos | none |

The CoinGecko key stays on the server and never reaches the browser.

## Hackathon

This project is a submission to the Long Tail hackathon by CoinGecko API and
Superteam, for the Consumer Apps track. The CoinGecko API supplies prices and
asset categories. Solana supplies balances, multipliers and supply.

## Credits

Data comes from Solana RPC, CoinGecko and the xStocks-Terminal asset list. Token
marks belong to their issuers. Figures are read live and are not investment
advice.
