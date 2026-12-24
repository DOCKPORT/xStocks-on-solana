/**
 * The portfolio exposure charts.
 *
 * One renderer serves all three charts. A chart is a list of weights: each row
 * holds a label and the share of the portfolio that label carries. The ticker
 * chart labels a row with the ticker and draws its mark. The sector and
 * industry charts label a row with the group name and draw no mark.
 *
 * Rows run largest weight first. The border steps along a green to red ramp by
 * row, not by figure: the bottom row takes green, the top row takes red, and
 * every row between takes its share of the distance. The ramp therefore looks
 * smooth whatever the weights are.
 *
 * Every chart divides by the same portfolio total, so a row in one chart means
 * the same share of the money as a row in another.
 */

import { formatPercent } from "./format.js";
import { isShownValue, positionValue, tickerLogo } from "./portfolio.js";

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
 * @returns {string} A CSS colour at 60 percent strength, so the border sits
 *   behind the text it frames.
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

function rowNode(entry, fraction, showLogo) {
  const row = document.createElement("li");
  row.className = "exposure__row";
  row.style.borderColor = gradientColor(fraction);

  const label = document.createElement("span");
  label.className = "exposure__ticker";
  label.textContent = entry.label;

  const weight = document.createElement("span");
  weight.className = "exposure__weight";
  weight.textContent = formatPercent(entry.weight);

  if (showLogo) {
    row.append(tickerLogo(entry.label), label, weight);
  } else {
    row.append(label, weight);
  }
  return row;
}

/**
 * Draw one weight chart.
 *
 * @param {HTMLElement} container The box to fill.
 * @param {Array<object>} holdings Holdings as sent by the wallet endpoint.
 * @param {Record<string, {price: string}>} prices Prices keyed by ticker.
 * @param {{labelOf?: (holding: object) => string, showLogo?: boolean}} options
 *   labelOf groups holdings under one name. showLogo draws the ticker mark, so
 *   it suits the ticker chart only.
 */
export function renderExposure(container, holdings, prices = {}, options = {}) {
  const { labelOf = (holding) => holding.ticker, showLogo = true } = options;

  /* One pass prices each holding once and keeps the running total. The three
     charts therefore read the list once, not twice. */
  const groups = new Map();
  let total = 0;
  for (const holding of holdings) {
    const value = positionValue(holding, prices);
    if (value === null || !isShownValue(value)) continue;

    total += value;
    const label = labelOf(holding);
    const entry = groups.get(label) ?? { label, value: 0 };
    entry.value += value;
    groups.set(label, entry);
  }

  const entries = [...groups.values()]
    .map((entry) => ({ ...entry, weight: (entry.value / total) * 100 }))
    .sort(
      (left, right) => right.weight - left.weight || left.label.localeCompare(right.label)
    );

  if (entries.length === 0) {
    const message = document.createElement("p");
    message.className = "text-muted";
    message.textContent = NO_VALUE_TEXT;
    container.replaceChildren(message);
    return;
  }

  const steps = entries.length - 1;
  const list = document.createElement("ul");
  list.className = "exposure__list";
  list.append(
    ...entries.map((entry, index) =>
      rowNode(entry, steps === 0 ? 0.5 : (steps - index) / steps, showLogo)
    )
  );
  container.replaceChildren(list);
}
