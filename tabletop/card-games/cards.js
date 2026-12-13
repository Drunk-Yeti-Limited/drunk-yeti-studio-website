(() => {
  const bar = document.querySelector('[data-filters]');
  if (!bar) return;
  const search = bar.querySelector('input');
  const selects = [...bar.querySelectorAll('select')];
  const items = [...document.querySelectorAll('[data-item]')];
  const status = document.querySelector('.cg-status');
  const clean = s => s.normalize('NFKD').toLowerCase().replace(/ar3na/g, 'arena')
    .replace(/[^a-z0-9]+/g, ' ').trim();
  const labels = items.map(item => clean([item.dataset.search, ...[...item.querySelectorAll('small,strong,p,span')].map(x => x.textContent)].join(' ')));
  function render() {
    const words = clean(search.value).split(' ');
    let found = 0;
    items.forEach((item,i) => {
      item.hidden = !words.every(word => labels[i].includes(word)) ||
        !selects.every(s => !s.value || item.dataset[s.dataset.key].split('|').includes(s.value));
      if (!item.hidden) found++;
    });
    document.querySelectorAll('.cg-group:not(.cg-archive)').forEach(group => {
      group.hidden = !group.querySelector('[data-item]:not([hidden])');
    });
    status.textContent = found ? `Showing ${found} of ${items.length} ${status.dataset.noun}` :
      'No matches. Try a shorter search or reset the filters.';
  }
  function reset() {
    search.value = '';
    selects.forEach(s => s.value = '');
    render();
  }
  bar.hidden = false;
  bar.addEventListener('input', render);
  bar.addEventListener('change', event => {
    const key = event.target.dataset.key;
    if (event.target.value && ['category','seats','suits'].includes(key)) {
      const fields = Object.fromEntries(selects.map(s => [s.dataset.key, s]));
      const deck = key === 'suits' || event.target.value === 'Playing decks';
      if (deck) fields.seats.value = '';
      else fields.suits.value = '';
      if (key === 'suits') fields.category.value = 'Playing decks';
      if (key === 'seats' && fields.category.value === 'Playing decks') fields.category.value = '';
    }
    render();
  });
  bar.querySelector('button').addEventListener('click', () => { reset(); search.focus(); });
  document.querySelectorAll('[data-pool]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      reset();
      bar.querySelector('[data-key="source"]').value = link.dataset.pool;
      render();
    });
  });
  function revealTarget() {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.hidden && target.matches('.cg-group,[data-item]')) {
      reset();
      target.scrollIntoView();
    }
  }
  window.addEventListener('hashchange', revealTarget);
  render();
  revealTarget();
  const dialog = document.querySelector('dialog');
  if (!dialog || !dialog.showModal) return;
  const image = dialog.querySelector('img');
  const link = dialog.querySelector('a');
  let active;
  function show(item) {
    active = item;
    const art = item.querySelector('img');
    image.src = art.src;
    image.alt = art.alt;
    link.href = '#' + item.id;
    link.textContent = item.id + ' ↗';
    dialog.setAttribute('aria-label', art.alt);
    if (!dialog.open) dialog.showModal();
  }
  function step(by) {
    const list = items.filter(i => !i.hidden);
    show(list[(list.indexOf(active)+by+list.length)%list.length]);
  }
  for (const item of items) {
    item.querySelector('[data-zoom]').addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      show(item);
    });
  }
  dialog.querySelector('[data-close]').onclick = link.onclick = () => dialog.close();
  dialog.querySelector('[data-prev]').onclick = () => step(-1);
  dialog.querySelector('[data-next]').onclick = () => step(1);
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') step(-1);
    if (event.key === 'ArrowRight') step(1);
  });
})();
