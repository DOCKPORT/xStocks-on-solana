/**
 * The wallet lookup.
 *
 * One form, two endpoints. The wallet and the market read run together, so the
 * prices arrive while the chain read is still going. The market answer is the
 * same for every wallet, so its 60-second tab cache makes a repeat lookup cost
 * nothing at CoinGecko.
 *
 * A market failure never hides a balance. The rows still draw, the two market
 * columns carry a dash, and the summary says why.
 */

import { ApiError, readJson } from "./api.js";
import { formatClock } from "./format.js";
import { renderHoldings, renderNotice } from "./render.js";

const form = document.querySelector("#wallet-form");
const field = document.querySelector("#wallet-address");
const button = form?.querySelector("button");
const result = document.querySelector("#wallet-result");
const rows = document.querySelector("#asset-rows");

const WAITING_TEXT = "Reading the wallet and the prices. This can take a moment.";
const NO_PRICE_NOTE = "Prices are unavailable right now.";

function setBusy(isBusy) {
  if (button) {
    button.disabled = isBusy;
    button.textContent = isBusy ? "Reading\u2026" : "Read holdings";
  }
  if (field) field.readOnly = isBusy;
}

function setSummary(text) {
  if (result) result.textContent = text;
}

function pricesFrom(outcome) {
  if (outcome.status !== "fulfilled") return {};
  const prices = outcome.value?.prices;
  return prices && typeof prices === "object" ? prices : {};
}

async function lookUp(address) {
  setBusy(true);
  setSummary("");
  if (rows) renderNotice(rows, WAITING_TEXT);

  const [walletOutcome, marketOutcome] = await Promise.allSettled([
    readJson("/api/wallet", { address }),
    readJson("/api/market"),
  ]);

  try {
    if (walletOutcome.status === "rejected") throw walletOutcome.reason;

    const payload = walletOutcome.value;
    const holdings = Array.isArray(payload.holdings) ? payload.holdings : [];
    const tracked = typeof payload.tracked === "number" ? payload.tracked : 0;
    const clock = formatClock(payload.fetched_at);
    const prices = pricesFrom(marketOutcome);

    if (!rows) return;
    if (holdings.length === 0) {
      renderNotice(rows, "This wallet holds none of the tracked xStocks.");
    } else {
      renderHoldings(rows, holdings, prices);
    }

    const held =
      holdings.length === 0
        ? "No tracked xStocks found in this wallet"
        : `${holdings.length} of ${tracked} tracked xStocks held`;

    const note = marketOutcome.status === "rejected" ? ` ${NO_PRICE_NOTE}` : "";
    setSummary(`${held}, read at ${clock}.${note}`);
  } catch (error) {
    const message = error instanceof ApiError ? error.message : "The lookup failed.";
    if (rows) renderNotice(rows, `Lookup failed: ${message}`);
    setSummary("");
  } finally {
    setBusy(false);
  }
}

if (form && field && rows) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const address = field.value.trim();
    if (address === "") {
      renderNotice(rows, "Enter a Solana address to read a wallet.");
      return;
    }
    void lookUp(address);
  });
}
