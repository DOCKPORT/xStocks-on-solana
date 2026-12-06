/**
 * Rows for the portfolio table.
 *
 * This step fills six columns: the ticker, the price, the 24-hour change, the
 * raw balance, the multiplied balance and the current multiplier. The market
 * cap and the scheduled multiplier wait for their inputs, so they carry a dash
 * and keep the column widths steady.
 */

import { DASH, changeDirection, formatAmount, formatChange, formatMultiplier, formatPrice } from "./format.js";

const COLUMN_COUNT = 8;

function cell(text, className) {
  const element = document.createElement("td");
  if (className) element.className = className;
  element.textContent = text;
  return element;
}

function multiplierCell(multiplier) {
  const element = cell("", "col-cur num");
  const value = document.createElement("span");
  value.className = "mult";
  value.textContent = formatMultiplier(multiplier);
  element.append(value);
  return element;
}

function holdingRow(holding, prices) {
  const market = prices[holding.ticker];
  const price = typeof market?.price === "string" ? formatPrice(market.price) : DASH;
  const change = typeof market?.change_24h === "string" ? formatChange(market.change_24h) : DASH;
  const direction = changeDirection(market?.change_24h ?? null);

  const row = document.createElement("tr");
  row.append(
    cell(holding.ticker, "col-ticker"),
    cell(price, "col-price num"),
    cell(change, direction === "" ? "num" : `num ${direction}`),
    cell(DASH, "col-cap num"),
    cell(formatAmount(holding.amount), "col-raw num"),
    cell(formatAmount(holding.multiplied), "col-mult num"),
    multiplierCell(holding.multiplier),
    cell(DASH, "col-sched num")
  );
  return row;
}

/**
 * Draw one row per holding.
 *
 * @param {HTMLTableSectionElement} body The table body to fill.
 * @param {Array<object>} holdings Holdings as sent by the wallet endpoint.
 * @param {Record<string, {price: string, change_24h: string|null}>} prices Prices
 *   as sent by the market endpoint, keyed by ticker.
 */
export function renderHoldings(body, holdings, prices = {}) {
  body.replaceChildren(...holdings.map((holding) => holdingRow(holding, prices)));
}

/**
 * Draw one message across the table, for a read in flight, an empty wallet or a
 * failure.
 *
 * @param {HTMLTableSectionElement} body The table body to fill.
 * @param {string} text The message to show.
 */
export function renderNotice(body, text) {
  const row = document.createElement("tr");
  const message = cell(text, "text-muted");
  message.colSpan = COLUMN_COUNT;
  row.append(message);
  body.replaceChildren(row);
}
