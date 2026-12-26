// Open the existing membership pane after the account module has installed its tabs.
// The dashboard still controls authentication and access to the pane.
function openMembership() {
  if (location.hash === '#frostpass') document.querySelector('nav [data-tab="frostpass"]')?.click();
}
window.addEventListener('hashchange', openMembership);
openMembership();
