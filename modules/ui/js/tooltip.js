/**
 * Tooltips that escape their box.
 *
 * A tip lives on the page body, not inside the table, because the table clips
 * anything that leaves its own box. Every element that carries a `data-tip`
 * attribute opens one tip on hover and on focus, so a keyboard reader reaches
 * the same words.
 */

const TIP_CLASS = "tip";
const TIP_GAP = 8;
const VIEWPORT_MARGIN = 8;

let tipNode = null;
let scrollBound = false;

function tip() {
  if (tipNode) return tipNode;

  tipNode = document.createElement("div");
  tipNode.className = TIP_CLASS;
  tipNode.setAttribute("role", "tooltip");
  document.body.append(tipNode);
  return tipNode;
}

function show(target) {
  const text = target.getAttribute("data-tip");
  if (!text) return;

  const node = tip();
  node.textContent = text;
  node.classList.add("is-open");

  const anchor = target.getBoundingClientRect();
  const width = node.offsetWidth;
  const left = Math.max(
    VIEWPORT_MARGIN,
    Math.min(anchor.right - width, window.innerWidth - width - VIEWPORT_MARGIN)
  );

  node.style.insetBlockStart = anchor.bottom + TIP_GAP + "px";
  node.style.insetInlineStart = left + "px";
}

function hide() {
  if (tipNode) tipNode.classList.remove("is-open");
}

/**
 * Attach the hover and focus behaviour to every hint under one root.
 *
 * @param {ParentNode} root The subtree to scan. Defaults to the document.
 */
export function wireTooltips(root = document) {
  /* A tip holds a fixed position, so it would strand over other rows when the
     page moves. Close it on the first scroll instead. The listener is added
     once, because this function runs again for every new table body. */
  if (!scrollBound) {
    window.addEventListener("scroll", hide, { passive: true });
    scrollBound = true;
  }

  for (const target of root.querySelectorAll("[data-tip]")) {
    target.addEventListener("mouseenter", () => show(target));
    target.addEventListener("focus", () => show(target));
    target.addEventListener("mouseleave", hide);
    target.addEventListener("blur", hide);
  }
}
