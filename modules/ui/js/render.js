/**
 * Rows for the portfolio table.
 *
 * This step fills eight columns: the ticker, the price, the 24-hour change, the
 * market cap, the current multiplier, the raw balance, the multiplied balance
 * and the position value. The table shows no scheduled multiplier: the app
 * reports the value the chain applies now, and nothing else.
 *
 * The market cap is price times the total scaled supply. It belongs to the
 * token, not to the holder: every wallet sees the same figure for a ticker.
 * The position value is the multiplied balance times the price. That one
 * belongs to the holder.
 *
 * The rows arrive sorted by position value, largest first. A row without a
 * price has no value, so it drops below every priced row. Equal values fall
 * back to ticker order, so the table never reshuffles at random.
 */

import {
  DASH,
  changeDirection,
  formatAmount,
  formatChange,
  formatMarketCap,
  formatMultiplier,
  formatPosition,
  formatPrice,
} from "./format.js";

const COLUMN_COUNT = 8;

function cell(text, className) {
  const element = document.createElement("td");
  if (className) element.className = className;
  element.textContent = text;
  return element;
}

function tickerCell(ticker) {
  const element = cell("", "col-ticker");
  const wrap = document.createElement("span");
  wrap.className = "asset";

  const logo = document.createElement("img");
  logo.className = "asset__logo";
  logo.src = "logos/" + ticker + ".png";
  logo.alt = "";
  logo.width = 24;
  logo.height = 24;
  logo.loading = "lazy";
  /* A ticker with no logo file keeps the same box, so the names stay aligned. */
  logo.addEventListener("error", () => {
    const marker = document.createElement("span");
    marker.className = "asset__logo asset__logo--empty";
    marker.textContent = ticker.slice(0, 2).toUpperCase();
    logo.replaceWith(marker);
  });

  const name = document.createElement("span");
  name.className = "asset__name";
  name.textContent = ticker;

  wrap.append(logo, name);
  element.append(wrap);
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

function marketCapCell(ticker, prices, supplies) {
  const price = prices[ticker]?.price;
  const supply = supplies[ticker]?.scaled_supply;
  if (typeof price !== "string" || typeof supply !== "string") return cell(DASH, "col-cap num");

  const cap = Number(price) * Number(supply);
  return cell(formatMarketCap(Number.isFinite(cap) ? cap : null), "col-cap num");
}

function positionValue(holding, prices) {
  const price = prices[holding.ticker]?.price;
  if (typeof price !== "string") return null;

  const value = Number(holding.multiplied) * Number(price);
  return Number.isFinite(value) ? value : null;
}

function positionCell(value) {
  return cell(formatPosition(value), "col-value num");
}

function byPositionValue(left, right) {
  if (left.value === null && right.value === null) {
    return left.holding.ticker.localeCompare(right.holding.ticker);
  }
  if (left.value === null) return 1;
  if (right.value === null) return -1;
  if (right.value !== left.value) return right.value - left.value;
  return left.holding.ticker.localeCompare(right.holding.ticker);
}

function holdingRow(holding, prices, supplies, value) {
  const market = prices[holding.ticker];
  const price = typeof market?.price === "string" ? formatPrice(market.price) : DASH;
  const change = typeof market?.change_24h === "string" ? formatChange(market.change_24h) : DASH;
  const direction = changeDirection(market?.change_24h ?? null);

  const row = document.createElement("tr");
  row.append(
    tickerCell(holding.ticker),
    cell(price, "col-price num"),
    cell(change, direction === "" ? "num" : `num ${direction}`),
    marketCapCell(holding.ticker, prices, supplies),
    multiplierCell(holding.multiplier),
    cell(formatAmount(holding.amount), "col-raw num"),
    cell(formatAmount(holding.multiplied), "col-mult num"),
    positionCell(value)
  );
  return row;
}

/**
 * Draw one row per holding, largest position value first.
 *
 * @param {HTMLTableSectionElement} body The table body to fill.
 * @param {Array<object>} holdings Holdings as sent by the wallet endpoint.
 * @param {Record<string, {price: string, change_24h: string|null}>} prices Prices
 *   as sent by the market endpoint, keyed by ticker.
 * @param {Record<string, {scaled_supply: string}>} supplies Supplies as sent by
 *   the chain endpoint, keyed by ticker.
 */
export function renderHoldings(body, holdings, prices = {}, supplies = {}) {
  const ordered = holdings
    .map((holding) => ({ holding, value: positionValue(holding, prices) }))
    .sort(byPositionValue);

  body.replaceChildren(
    ...ordered.map(({ holding, value }) => holdingRow(holding, prices, supplies, value))
  );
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
