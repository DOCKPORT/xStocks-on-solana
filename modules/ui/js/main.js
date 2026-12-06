/**
 * The wallet lookup.
 *
 * One form, one endpoint. The address goes to /api/wallet, the answer fills the
 * portfolio table, and a line above it reports what came back. Every failure
 * reaches the page as text, so a bad address never leaves an empty table.
 */

import { ApiError, readJson } from "./api.js";
import { formatClock } from "./format.js";
import { renderHoldings, renderNotice } from "./render.js";

const form = document.querySelector("#wallet-form");
const field = document.querySelector("#wallet-address");
const button = form?.querySelector("button");
const result = document.querySelector("#wallet-result");
const rows = document.querySelector("#asset-rows");

const WAITING_TEXT = "Reading the wallet and the multipliers. This can take a moment.";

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

async function lookUp(address) {
  setBusy(true);
  setSummary("");
  if (rows) renderNotice(rows, WAITING_TEXT);

  try {
    const payload = await readJson("/api/wallet", { address });
    const holdings = Array.isArray(payload.holdings) ? payload.holdings : [];
    const tracked = typeof payload.tracked === "number" ? payload.tracked : 0;
    const clock = formatClock(payload.fetched_at);

    if (!rows) return;
    if (holdings.length === 0) {
      renderNotice(rows, "This wallet holds none of the tracked xStocks.");
    } else {
      renderHoldings(rows, holdings);
    }

    setSummary(
      holdings.length === 0
        ? `No tracked xStocks found in this wallet, read at ${clock}.`
        : `${holdings.length} of ${tracked} tracked xStocks held, read at ${clock}.`
    );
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
