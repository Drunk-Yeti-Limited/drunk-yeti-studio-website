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

for (const card of document.querySelectorAll(".island-grid article")) {
  const row = card.querySelector(".island-code");
  const code = row?.querySelector("strong")?.textContent.trim();
  if (code && card.querySelector(".release")?.href.endsWith("/" + code)) {
    addCopyButton(row, "Copy code", card.querySelector("h2").textContent, code);
  }
}
for (const preview of document.querySelectorAll(".festival-card")) {
  const link = preview.querySelector("h3 a");
  const url = new URL(document.querySelector('link[rel="canonical"]').href);
  url.hash = preview.id;
  addCopyButton(preview.querySelector(".festival-actions"), "Copy preview link", link.textContent, url.href);
}
