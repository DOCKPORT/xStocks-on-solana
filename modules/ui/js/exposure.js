/**
 * The weight by ticker.
 *
 * A vertical list, largest weight first. Each row is a pill of its own: the
 * mark, the ticker, then the figure at the far end. The border steps along a
 * green to red ramp by row, not by figure: the bottom row takes green, the top
 * row takes red, and every row between takes its share of the distance. The
 * ramp therefore looks smooth whatever the weights are.
 *
 * The weight is the value of the holding over the value of the whole portfolio,
 * so the column adds up to 100 percent.
 */

import { formatPercent } from "./format.js";
import { positionValue, tickerLogo, totalValue } from "./portfolio.js";

const NO_VALUE_TEXT = "No priced holdings to weigh yet.";

/* The ramp runs from green at the smallest weight to red at the largest. Each
   stop holds red, green and blue, so the colour can be mixed without parsing
   hex text. */
const STOPS = [
  { at: 0, red: 20, green: 241, blue: 149 },
  { at: 0.5, red: 250, green: 204, blue: 21 },
  { at: 1, red: 239, green: 68, blue: 68 },
];

function mixChannel(from, to, part) {
  return Math.round(from + (to - from) * part);
}

/**
 * Return the gradient colour for one share of the range.
 *
 * @param {number} fraction Position in the range, where 0 is the smallest and
 *   1 is the largest.
 * @returns {string} A CSS colour at half strength, so the border sits behind
 *   the text it frames.
 */
function gradientColor(fraction) {
  const position = Math.min(Math.max(fraction, 0), 1);

  let lower = STOPS[0];
  let upper = STOPS[STOPS.length - 1];
  for (let index = 1; index < STOPS.length; index += 1) {
    if (position <= STOPS[index].at) {
      lower = STOPS[index - 1];
      upper = STOPS[index];
      break;
    }
  }

  const span = upper.at - lower.at;
  const part = span === 0 ? 0 : (position - lower.at) / span;

  const red = mixChannel(lower.red, upper.red, part);
  const green = mixChannel(lower.green, upper.green, part);
  const blue = mixChannel(lower.blue, upper.blue, part);
  return "rgb(" + red + " " + green + " " + blue + " / 60%)";
}

function rowNode(entry, fraction) {
  const row = document.createElement("li");
  row.className = "exposure__row";
  row.style.borderColor = gradientColor(fraction);

  const ticker = document.createElement("span");
  ticker.className = "exposure__ticker";
  ticker.textContent = entry.ticker;

  const weight = document.createElement("span");
  weight.className = "exposure__weight";
  weight.textContent = formatPercent(entry.weight);

  row.append(tickerLogo(entry.ticker), ticker, weight);
  return row;
}

/**
 * Draw the weight list.
 *
 * @param {HTMLElement} container The box to fill.
 * @param {Array<object>} holdings Holdings as sent by the wallet endpoint.
 * @param {Record<string, {price: string}>} prices Prices keyed by ticker.
 */
export function renderExposure(container, holdings, prices = {}) {
  const total = totalValue(holdings, prices);

  const entries = holdings
    .map((holding) => {
      const value = positionValue(holding, prices);
      return value === null ? null : { ticker: holding.ticker, value };
    })
    .filter((entry) => entry !== null && entry.value > 0)
    .map((entry) => ({ ...entry, weight: (entry.value / total) * 100 }))
    .sort((left, right) => right.weight - left.weight);

  if (entries.length === 0) {
    const message = document.createElement("p");
    message.className = "text-muted";
    message.textContent = NO_VALUE_TEXT;
    container.replaceChildren(message);
    return;
  }

  const list = document.createElement("ul");
  list.className = "exposure__list";
  const steps = entries.length - 1;
  list.append(
    ...entries.map((entry, index) =>
      rowNode(entry, steps === 0 ? 0.5 : (steps - index) / steps)
    )
  );
  container.replaceChildren(list);
}
