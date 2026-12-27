// Codes belong only to published releases. Previews share a link to this page.
function addCopyButton(row, label, title, value) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "copy-island";
  button.textContent = label;
  button.setAttribute("aria-label", label + " for " + title);
  button.setAttribute("aria-live", "polite");
  let reset;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(value);
      button.textContent = "Copied!";
      button.setAttribute("aria-label", "Copied for " + title);
      clearTimeout(reset);
      reset = setTimeout(() => {
        button.textContent = label;
        button.setAttribute("aria-label", label + " for " + title);
      }, 2000);
    } catch {
      const input = document.createElement("input");
      input.className = "copy-manual";
      input.readOnly = true;
      input.value = value;
      input.setAttribute("aria-label", label + " manually for " + title);
      button.replaceWith(input);
      input.focus();
      input.select();
    }
  });
  row.append(button);
}

for (const card of document.querySelectorAll(".island-grid article, .festival-card, .table-preview, .peak-feature")) {
  const row = card.querySelector(".island-code");
  const code = row?.querySelector("strong")?.textContent.trim();
  const release = card.querySelector(".release");
  if (release || row) {
    if (/^\d{4}-\d{4}-\d{4}$/.test(code) &&
        release?.href === "https://www.fortnite.com/creative/island-codes/" + code) {
      addCopyButton(row, "Copy code", card.querySelector("h2, h3").textContent, code);
    }
    continue;
  }
  const link = card.querySelector("h3 a, h2");
  const actions = card.querySelector(".festival-actions");
  if (!link || !actions || !card.id) continue;
  const url = new URL(document.querySelector('link[rel="canonical"]').href);
  url.hash = card.id;
  addCopyButton(actions, "Copy preview link", link.textContent, url.href);
}
