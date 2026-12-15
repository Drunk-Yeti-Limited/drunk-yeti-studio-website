(() => {
  const tools = document.querySelector('.port-tools');
  const search = tools.querySelector('input');
  const clear = tools.querySelector('button');
  const games = [...document.querySelectorAll('.port')];
  const dialog = document.querySelector('.port-zoom');
  const normalize = s => s.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const filter = () => {
    const terms = normalize(search.value).split(' ');
    let visible = 0;
    for (const game of games) {
      const copy = normalize(game.textContent + ' ' + game.id);
      game.hidden = !terms.every(term => copy.includes(term));
      if (!game.hidden) visible++;
    }
    clear.hidden = !search.value;
    tools.querySelector('output').textContent = visible === 1 ? '1 game' : visible ? visible + ' games' : 'No matches';
  };
  tools.hidden = false;
  search.addEventListener('input', filter);
  clear.addEventListener('click', () => { search.value = ''; filter(); search.focus(); });
  window.addEventListener('hashchange', () => {
    const game = games.find(g => '#' + g.id === location.hash);
    if (game?.hidden) { search.value = ''; filter(); game.scrollIntoView(); }
  });
  const plainClick = e => !(e.ctrlKey || e.shiftKey || e.metaKey || e.altKey);
  for (const game of games) {
    const screen = game.querySelector('.screen');
    const img = screen.querySelector('img');
    const views = game.querySelectorAll('.port-views a');
    for (const view of views) view.addEventListener('click', e => {
      if (!plainClick(e)) return;
      e.preventDefault();
      for (const link of views) link.removeAttribute('aria-current');
      view.setAttribute('aria-current', 'true');
      img.src = screen.href = view.href;
      img.dataset.system = view.dataset.system;
      img.alt = game.querySelector('h2').textContent + ' on ' + view.dataset.system;
    });
    if (dialog.showModal) screen.addEventListener('click', e => {
      if (!plainClick(e)) return;
      e.preventDefault();
      const preview = dialog.querySelector('img');
      preview.src = img.src;
      preview.alt = img.alt;
      preview.dataset.system = img.dataset.system || 'SNES';
      dialog.querySelector('p').textContent = img.alt;
      dialog.showModal();
    });
  }
  dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });
})();
