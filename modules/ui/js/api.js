/**
 * One reader for the JSON endpoints.
 *
 * Each response is kept in sessionStorage for a minute, so a repeat lookup does
 * not hit Solana RPC again. The cache lives in the tab, so a reload keeps it and
 * a new tab starts clean.
 */

const CACHE_PREFIX = "xstocks-cache:";
const CACHE_TTL_MS = 60_000;

/** An error that carries the message the endpoint sent. */
export class ApiError extends Error {}

function cacheKey(url) {
  return CACHE_PREFIX + url;
}

/** Drop one stored entry. A blocked store is not worth a failed lookup. */
function dropCache(key) {
  try {
    window.sessionStorage.removeItem(key);
  } catch (error) {
    /* Nothing to do. The entry cannot be read either. */
  }
}

function readCache(url) {
  const key = cacheKey(url);
  let stored;
  try {
    stored = window.sessionStorage.getItem(key);
  } catch (error) {
    return null;
  }
  if (!stored) return null;

  let entry;
  try {
    entry = JSON.parse(stored);
  } catch (error) {
    dropCache(key);
    return null;
  }
  if (!entry || typeof entry.savedAt !== "number") {
    dropCache(key);
    return null;
  }
  if (Date.now() - entry.savedAt > CACHE_TTL_MS) {
    dropCache(key);
    return null;
  }
  return entry.body ?? null;
}

function writeCache(url, body) {
  try {
    window.sessionStorage.setItem(
      cacheKey(url),
      JSON.stringify({ savedAt: Date.now(), body })
    );
  } catch (error) {
    /* A full or blocked store is not worth a failed lookup. */
  }
}

/**
 * Read one endpoint and return the decoded body.
 *
 * @param {string} route Endpoint path, for example "/api/wallet".
 * @param {Record<string, string>} params Query values. Empty values are skipped.
 * @returns {Promise<object>} The decoded JSON body.
 * @throws {ApiError} When the endpoint answers with an error status.
 */
export async function readJson(route, params = {}) {
  const url = new URL(route, window.location.origin);
  for (const [name, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    url.searchParams.set(name, String(value));
  }

  const cached = readCache(url.toString());
  if (cached) return cached;

  let response;
  try {
    response = await fetch(url.toString(), { headers: { Accept: "application/json" } });
  } catch (error) {
    throw new ApiError("The network did not answer. Check the connection.");
  }

  let body;
  try {
    body = await response.json();
  } catch (error) {
    throw new ApiError("The server did not send JSON.");
  }

  if (!response.ok) {
    const message = typeof body?.error === "string" ? body.error : `Request failed with status ${response.status}`;
    throw new ApiError(message);
  }

  writeCache(url.toString(), body);
  return body;
}
