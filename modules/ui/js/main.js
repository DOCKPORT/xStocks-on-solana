/**
 * The wallet lookup.
 *
 * One form, four reads. The wallet, the market and the category bank start
 * together. The chain read follows the wallet, because it needs the ticker
 * list, and it asks only for the held mints, so it costs one small batch.
 *
 * A failing provider never hides a balance. The rows still draw, the affected
 * columns carry a dash, and the summary says what is missing.
 */

import { ApiError, readJson } from "./api.js";
import { renderExposure } from "./exposure.js";
import { formatPosition } from "./format.js";
import { totalValue } from "./portfolio.js";
import { renderHoldings, renderNotice } from "./render.js";
import { wireTooltips } from "./tooltip.js";
import { VERSION } from "./version.js";

const form = document.querySelector("#wallet-form");
const field = document.querySelector("#wallet-address");
const button = form?.querySelector("button");
const result = document.querySelector("#wallet-result");
const rows = document.querySelector("#asset-rows");
const totalLabel = document.querySelector("#portfolio-value");
const tickerChart = document.querySelector("#exposure-chart");
const sectorChart = document.querySelector("#exposure-sector");
const industryChart = document.querySelector("#exposure-industry");
const versionLabel = document.querySelector("#app-version");

const WAITING_TEXT = "Reading the wallet, the prices and the supply. This can take a moment.";
const WAITING_CHART_TEXT = "Reading the wallet\u2026";
const NO_PRICE_NOTE = "Prices are unavailable right now.";
const NO_SUPPLY_NOTE = "Market caps are unavailable right now.";
const EMPTY_CHART_TEXT = "The portfolio did not load.";
const UNKNOWN_LABEL = "Unclassified";
const CATEGORY_PATH = "/data/xstocks-categories.json";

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

/** Show the sum of the position values beside the table heading. */
function setPortfolioValue(value) {
  if (totalLabel) totalLabel.textContent = formatPosition(value);
}

/** Replace every chart with one message, for a lookup that failed. */
function noteCharts(text) {
  for (const chart of [tickerChart, sectorChart, industryChart]) {
    if (!chart) continue;

    const note = document.createElement("p");
    note.className = "text-muted";
    note.textContent = text;
    chart.replaceChildren(note);
  }
}

/** Return the value when it is an object, or an empty object. */
function asObject(value) {
  return value && typeof value === "object" ? value : {};
}

function pricesFrom(outcome) {
  if (outcome.status !== "fulfilled") return {};
  return asObject(outcome.value?.prices);
}

function categoriesFrom(outcome) {
  if (outcome.status !== "fulfilled") return {};
  return asObject(outcome.value);
}

/**
 * Return the sector or the industry of a ticker, or the fallback label.
 *
 * @param {Record<string, {sector: string, industry: string}>} categories The
 *   category bank, keyed by ticker.
 * @param {string} ticker The xStock symbol.
 * @param {"sector"|"industry"} key The field to read.
 * @returns {string} The label.
 */
function categoryOf(categories, ticker, key) {
  const value = categories[ticker]?.[key];
  return typeof value === "string" && value !== "" ? value : UNKNOWN_LABEL;
}

async function suppliesFor(holdings) {
  if (holdings.length === 0) return { supplies: {}, failed: false };

  const tickers = holdings.map((holding) => holding.ticker).join(",");
  try {
    const payload = await readJson("/api/chain", { tickers });
    return { supplies: asObject(payload?.tickers), failed: false };
  } catch (error) {
    return { supplies: {}, failed: true };
  }
}

function drawCharts(holdings, prices, categories) {
  if (tickerChart) renderExposure(tickerChart, holdings, prices);
  if (sectorChart) {
    renderExposure(sectorChart, holdings, prices, {
      labelOf: (holding) => categoryOf(categories, holding.ticker, "sector"),
      showLogo: false,
    });
  }
  if (industryChart) {
    renderExposure(industryChart, holdings, prices, {
      labelOf: (holding) => categoryOf(categories, holding.ticker, "industry"),
      showLogo: false,
    });
  }
}

async function lookUp(address) {
  setBusy(true);
  setSummary("");
  if (rows) renderNotice(rows, WAITING_TEXT);

  /* The old figures leave at once, so a second lookup never shows the previous
     wallet while the new one loads. */
  noteCharts(WAITING_CHART_TEXT);
  setPortfolioValue(0);

  const [walletOutcome, marketOutcome, categoryOutcome] = await Promise.allSettled([
    readJson("/api/wallet", { address }),
    readJson("/api/market"),
    readJson(CATEGORY_PATH),
  ]);

  try {
    if (walletOutcome.status === "rejected") throw walletOutcome.reason;

    const payload = walletOutcome.value;
    const holdings = Array.isArray(payload.holdings) ? payload.holdings : [];
    const tracked = typeof payload.tracked === "number" ? payload.tracked : 0;
    const prices = pricesFrom(marketOutcome);
    const categories = categoriesFrom(categoryOutcome);
    const { supplies, failed: supplyFailed } = await suppliesFor(holdings);

    if (!rows) return;
    if (holdings.length === 0) {
      renderNotice(rows, "This wallet holds none of the tracked xStocks.");
    } else {
      renderHoldings(rows, holdings, prices, supplies);
      /* The rows are new, so their hints need the same wiring as the header. */
      wireTooltips(rows);
    }
    drawCharts(holdings, prices, categories);
    setPortfolioValue(holdings.length === 0 ? 0 : totalValue(holdings, prices));

    const held =
      holdings.length === 0
        ? "No tracked xStocks found in this wallet"
        : `${holdings.length} of ${tracked} tracked xStocks held`;

    const notes = [];
    if (marketOutcome.status === "rejected") notes.push(NO_PRICE_NOTE);
    else if (supplyFailed) notes.push(NO_SUPPLY_NOTE);

    const tail = notes.length === 0 ? "" : ` ${notes.join(" ")}`;
    const prefix = payload.demo === true ? "Demo wallet. " : "";
    setSummary(`${prefix}${held}.${tail}`);
  } catch (error) {
    const message = error instanceof ApiError ? error.message : "The lookup failed.";
    if (rows) renderNotice(rows, `Lookup failed: ${message}`);
    noteCharts(EMPTY_CHART_TEXT);
    setPortfolioValue(0);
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

if (versionLabel) versionLabel.textContent = VERSION;
wireTooltips();
