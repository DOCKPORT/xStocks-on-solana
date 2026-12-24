/**
 * The portfolio figures, in one place.
 *
 * The table and the exposure chart both need the value of a holding. They read
 * it here, so the two can never disagree about a number the reader compares
 * across the page.
 */

/**
 * Build the logo for a ticker.
 *
 * The image takes 24px as its declared size. A stylesheet may shrink it in a
 * tighter block. A missing file swaps in a two-letter box of the same size, so
 * the names stay aligned.
 *
 * @param {string} ticker The xStock symbol.
 * @returns {HTMLElement} An image, or the fallback box.
 */
export function tickerLogo(ticker) {
  const logo = document.createElement("img");
  logo.className = "asset__logo";
  logo.src = "logos/" + ticker + ".png";
  logo.alt = "";
  logo.width = 24;
  logo.height = 24;
  logo.loading = "lazy";

  logo.addEventListener("error", () => {
    const marker = document.createElement("span");
    marker.className = "asset__logo asset__logo--empty";
    marker.textContent = ticker.slice(0, 2).toUpperCase();
    logo.replaceWith(marker);
  });

  return logo;
}

/**
 * The value of one holding in dollars.
 *
 * @param {object} holding A holding as sent by the wallet endpoint.
 * @param {Record<string, {price: string}>} prices Prices keyed by ticker.
 * @returns {number|null} The value, or null when the price is unknown.
 */
export function positionValue(holding, prices) {
  const price = prices[holding.ticker]?.price;
  if (typeof price !== "string") return null;

  const value = Number(holding.multiplied) * Number(price);
  return Number.isFinite(value) ? value : null;
}

/* The smallest position value the page shows. A figure below half a cent
   prints as $0.00, so the row adds nothing to the reader. */
const MIN_SHOWN_VALUE = 0.005;

/**
 * Report whether a position value is large enough to show.
 *
 * @param {number|null} value The value in dollars, or null when the price is
 *   unknown.
 * @returns {boolean} True when the value is known and at or above half a cent.
 */
export function isShownValue(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= MIN_SHOWN_VALUE;
}

/**
 * The value of every priced holding, added together.
 *
 * @param {Array<object>} holdings Holdings as sent by the wallet endpoint.
 * @param {Record<string, {price: string}>} prices Prices keyed by ticker.
 * @returns {number} The total, or 0 when no holding carries a price.
 */
export function totalValue(holdings, prices) {
  return holdings.reduce((sum, holding) => {
    const value = positionValue(holding, prices);
    return value === null ? sum : sum + value;
  }, 0);
}
