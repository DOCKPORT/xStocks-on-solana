/**
 * The wallet lookup.
 *
 * One form, three reads. The wallet and the market read start together. The
 * chain read follows the wallet, because it needs the ticker list, and it asks
 * only for the held mints, so it costs one small batch.
 *
 * A failing provider never hides a balance. The rows still draw, the affected
 * columns carry a dash, and the summary says what is missing.
 */

import { ApiError, readJson } from "./api.js";
import { renderExposure } from "./exposure.js";
import { renderHoldings, renderNotice } from "./render.js";

const form = document.querySelector("#wallet-form");
const field = document.querySelector("#wallet-address");
const button = form?.querySelector("button");
const result = document.querySelector("#wallet-result");
const rows = document.querySelector("#asset-rows");
const chart = document.querySelector("#exposure-chart");

const WAITING_TEXT = "Reading the wallet, the prices and the supply. This can take a moment.";
const NO_PRICE_NOTE = "Prices are unavailable right now.";
const NO_SUPPLY_NOTE = "Market caps are unavailable right now.";
const EMPTY_CHART_TEXT = "The portfolio did not load.";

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

function setChartNote(text) {
  if (!chart) return;

  const note = document.createElement("p");
  note.className = "text-muted";
  note.textContent = text;
  chart.replaceChildren(note);
}

function pricesFrom(outcome) {
  if (outcome.status !== "fulfilled") return {};
  const prices = outcome.value?.prices;
  return prices && typeof prices === "object" ? prices : {};
}

async function suppliesFor(holdings) {
  if (holdings.length === 0) return { supplies: {}, failed: false };

  const tickers = holdings.map((holding) => holding.ticker).join(",");
  try {
    const payload = await readJson("/api/chain", { tickers });
    const supplies = payload?.tickers;
    return { supplies: supplies && typeof supplies === "object" ? supplies : {}, failed: false };
  } catch (error) {
    return { supplies: {}, failed: true };
  }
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
    const prices = pricesFrom(marketOutcome);
    const { supplies, failed: supplyFailed } = await suppliesFor(holdings);

    if (!rows) return;
    if (holdings.length === 0) {
      renderNotice(rows, "This wallet holds none of the tracked xStocks.");
    } else {
      renderHoldings(rows, holdings, prices, supplies);
    }
    if (chart) renderExposure(chart, holdings, prices);

    const held =
      holdings.length === 0
        ? "No tracked xStocks found in this wallet"
        : `${holdings.length} of ${tracked} tracked xStocks held`;

    const notes = [];
    if (marketOutcome.status === "rejected") notes.push(NO_PRICE_NOTE);
    else if (supplyFailed) notes.push(NO_SUPPLY_NOTE);

    const tail = notes.length === 0 ? "" : ` ${notes.join(" ")}`;
    setSummary(`${held}.${tail}`);
  } catch (error) {
    const message = error instanceof ApiError ? error.message : "The lookup failed.";
    if (rows) renderNotice(rows, `Lookup failed: ${message}`);
    setChartNote(EMPTY_CHART_TEXT);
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
