/**
 * Text for the figures.
 *
 * The endpoints send numbers as strings, because a multiplier carries sixteen
 * digits and a JavaScript number would lose the tail. So the values are cut as
 * text, never parsed as a number. No rounding error can enter here.
 */

/** The mark for a value that is not known yet. */
export const DASH = "\u2014";

const AMOUNT_DECIMALS = 8;
const MULTIPLIER_DECIMALS = 6;

/** Return True when the value is a string that holds more than blank space. */
function isText(value) {
  return typeof value === "string" && value.trim() !== "";
}

/** Split decimal text into whole and fraction parts, or null when unusable. */
function digitsOf(text) {
  const [whole, fraction = ""] = text.split(".");
  return /^\d+$/.test(whole) ? { whole, fraction } : null;
}

function groupInteger(digits) {
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

function cutFraction(fraction, decimals) {
  const cut = fraction.slice(0, decimals).replace(/0+$/, "");
  return cut;
}

/**
 * Format a token amount: thousands separators, at most eight decimals, and no
 * trailing zeros. A tiny balance keeps its digits, so 0.00000004 stays visible.
 *
 * @param {string} value Amount as text, for example "4.67438583".
 * @returns {string} The figure, or a dash when the text is unusable.
 */
export function formatAmount(value) {
  if (!isText(value)) return DASH;

  const parts = digitsOf(value);
  if (parts === null) return DASH;

  const trimmed = cutFraction(parts.fraction, AMOUNT_DECIMALS);
  const grouped = groupInteger(parts.whole);
  return trimmed === "" ? grouped : `${grouped}.${trimmed}`;
}

/**
 * Format a multiplier: at most six decimals, and no trailing zeros, so an
 * unchanged asset reads as 1.
 *
 * @param {string} value Multiplier as text, for example "1.1111702431421877".
 * @returns {string} The figure, or a dash when the text is unusable.
 */
export function formatMultiplier(value) {
  if (!isText(value)) return DASH;

  const parts = digitsOf(value);
  if (parts === null) return DASH;

  const trimmed = cutFraction(parts.fraction, MULTIPLIER_DECIMALS);
  return trimmed === "" ? parts.whole : `${parts.whole}.${trimmed}`;
}

/**
 * Format a price: a dollar sign, thousands separators and two decimals.
 *
 * @param {string} value Price as text, for example "245.67".
 * @returns {string} The figure, or a dash when the text is unusable.
 */
export function formatPrice(value) {
  if (!isText(value)) return DASH;

  const parts = digitsOf(value);
  if (parts === null) return DASH;

  const padded = parts.fraction.slice(0, 2).padEnd(2, "0");
  return "\u0024" + groupInteger(parts.whole) + "." + padded;
}

/**
 * Format a 24-hour change: an arrow, two decimals and a percent mark. The arrow
 * carries the direction, so the figure still reads without colour.
 *
 * @param {string|null} value Change as text, for example "-1.23".
 * @returns {string} The figure, or a dash when the text is absent.
 */
export function formatChange(value) {
  if (!isText(value)) return DASH;

  const parts = digitsOf(value.replace(/^[+-]/, ""));
  if (parts === null) return DASH;

  const direction = changeDirection(value);
  const arrow = direction === "down" ? "\u2193" : direction === "up" ? "\u2191" : "";
  const padded = parts.fraction.slice(0, 2).padEnd(2, "0");
  const figure = `${groupInteger(parts.whole)}.${padded}%`;
  return arrow === "" ? figure : `${arrow} ${figure}`;
}

/**
 * Report the direction of a figure, so the cell can carry the colour.
 *
 * @param {string|null} value Change as text.
 * @returns {"up"|"down"|""} The class name, or an empty string.
 */
export function changeDirection(value) {
  if (!isText(value)) return "";

  const unsigned = value.replace(/^[+-]/, "");
  if (!/^\d+(\.\d+)?$/.test(unsigned)) return "";
  if (/^0(\.0+)?$/.test(unsigned)) return "";
  return value.startsWith("-") ? "down" : "up";
}

const CAP_UNITS = [
  { size: 1e12, mark: "T" },
  { size: 1e9, mark: "B" },
  { size: 1e6, mark: "M" },
  { size: 1e3, mark: "K" },
];

/**
 * Format a market value short: 1.2B dollars, 345.6M dollars. Two figures are
 * enough, because a supply times a price is never exact to the dollar.
 *
 * @param {number|null} value The value in dollars, or null when it is unknown.
 * @returns {string} The figure, or a dash when the value is unusable.
 */
export function formatMarketCap(value) {
  if (typeof value !== "number" || !Number.isFinite(value) || value <= 0) return DASH;

  for (const unit of CAP_UNITS) {
    if (value >= unit.size) {
      return "\u0024" + (value / unit.size).toFixed(1) + unit.mark;
    }
  }
  return "\u0024" + value.toFixed(2);
}

/**
 * Format the dollar value of one position: separators and two decimals. A
 * holding worth less than a cent prints as an exact zero in the same style as
 * every other figure, so the column stays uniform.
 *
 * @param {number|null} value The value in dollars, or null when it is unknown.
 * @returns {string} The figure, or a dash when the value is unusable.
 */
export function formatPosition(value) {
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return DASH;

  const [whole, fraction] = value.toFixed(2).split(".");
  return "\u0024" + groupInteger(whole) + "." + fraction;
}

/**
 * Format a share of the portfolio: two decimals and a percent mark.
 *
 * @param {number|null} value The share as a number, for example 38.356.
 * @returns {string} The figure, or a dash when the value is unusable.
 */
export function formatPercent(value) {
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return DASH;

  const [whole, fraction] = value.toFixed(2).split(".");
  return groupInteger(whole) + "." + fraction + "%";
}

