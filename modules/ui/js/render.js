/**
 * Rows for the portfolio table.
 *
 * This step fills four columns: the ticker, the raw balance, the multiplied
 * balance and the current multiplier. The market columns and the scheduled
 * multiplier wait for their endpoints, so they carry a dash and keep the
 * column widths steady.
 */

import { DASH, formatAmount, formatMultiplier } from "./format.js";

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

function holdingRow(holding) {
  const row = document.createElement("tr");
  row.append(
    cell(holding.ticker, "col-ticker"),
    cell(DASH, "num"),
    cell(DASH, "num"),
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
 */
export function renderHoldings(body, holdings) {
  body.replaceChildren(...holdings.map(holdingRow));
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
