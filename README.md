# xStocks on <img src="logos/solana_brand/solanaLogo.svg" alt="Solana" height="18" valign="middle">

Paste a Solana wallet address and see its tokenized-stock portfolio.

## What you get

- The xStocks the wallet holds, with price, market cap and dollar value.
- The raw balance, the multiplied balance and the current multiplier.
- The portfolio total, beside the table heading.
- Three allocation charts: by ticker, by sector and by industry.

## The idea

Every xStock carries a multiplier that the Solana chain applies to the balance.
A holder of 4.67 STRCx at a multiplier of 1.11117 owns 5.19 STRCx of exposure,
with no claim and no transaction.

So a balance is not a fixed number. This app reads the multiplier live and shows
what each holding is worth now.

## Hackathon

This project is a submission to the Long Tail hackathon by CoinGecko API and
Superteam, for the Consumer Apps track. The CoinGecko API supplies prices and
asset categories. Solana supplies balances, multipliers and supply.

## Credits

Data comes from Solana RPC, CoinGecko and the xStocks-Terminal asset list. Token
marks belong to their issuers. Figures are read live and are not investment
advice.
