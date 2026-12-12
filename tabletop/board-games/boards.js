(() => {
  const form = document.querySelector('.bg-filters');
  if (form) {
    const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
    const games = [...document.querySelectorAll('#board-list > li')].map(item =>
      ({item, ...item.dataset, text: normalize(item.textContent+' '+item.dataset.search)}));
    const status = document.querySelector('.bg-count');
    const { q, players, mode } = form.elements;
    const fields = [q, players, mode];
    function filter() {
      const words = normalize(q.value).split(' ');
      let count = 0;
      for (const g of games) {
        const matched = (!players.value || (+g.min <= +players.value && +players.value <= +g.max))
          && (!mode.value || g.mode === mode.value) && words.every(w => g.text.includes(w));
        g.item.hidden = !matched;
        if (matched) count++;
      }
      status.textContent = count ? count + (count === 1 ? ' game' : ' games') : 'No matches. Try a different player count or clear the filters.';
      const url = new URL(location.href);
      for (const el of fields) {
        if (el.value) url.searchParams.set(el.name, el.value);
        else url.searchParams.delete(el.name);
      }
      history.replaceState(null,'',url);
    }
    function restore() {
      const params = new URLSearchParams(location.search);
      fields.forEach(el => el.value = (params.get(el.name) || '').slice(0,100));
      filter();
    }
    form.hidden = false;
    form.addEventListener('input',filter);
    form.addEventListener('submit',e => { e.preventDefault(); filter(); });
    form.addEventListener('reset',e => {
      e.preventDefault();
      fields.forEach(el => el.value = '');
      filter();
      q.focus();
    });
    window.addEventListener('pageshow',restore);
    restore();
  }
  const tabs = document.querySelector('.bg-thumbs');
  if (tabs) {
    const buttons = [...tabs.querySelectorAll('button')];
    function choose(button) {
      for (const b of buttons) {
        document.getElementById(b.getAttribute('aria-controls')).hidden = b !== button;
        b.setAttribute('aria-pressed',String(b === button));
      }
    }
    tabs.hidden = false;
    buttons.forEach(b => b.addEventListener('click',() => choose(b)));
    choose(buttons[0]);
  }
})();