(() => {
  const get = k => {try {return localStorage.getItem(k);} catch {return null;}};
  const books = [...document.querySelectorAll('.issue')];
  const input = document.querySelector('.comic-menu input');
  const shuffle = document.querySelector('#shuffle');
  const match = s => s.toLowerCase().replace(/[^a-z0-9]/g,'');
  function filter() {
    let n = 0;
    books.forEach(b => {
      b.hidden = !match(b.querySelector('h2').textContent).includes(match(input.value));
      if (!b.hidden) n++;
    });
    document.querySelector('#count').textContent = n ? n + (n===1 ? ' online edition' : ' online editions') : 'No matching editions. Try another title.';
    shuffle.disabled = !n;
  }
  input.oninput = filter;
  shuffle.onclick = () => {
    const visible = books.filter(b => !b.hidden);
    visible[Math.floor(Math.random()*visible.length)].querySelector('.read').click();
  };
  function resume() {
    const last = get('last-edition');
    const card = books.find(b => b.dataset.id === last);
    if (!card) return;
    const p = Number(get('portfolio-reader:'+last));
    if (p < 2) return;
    const box = document.querySelector('.resume');
    const link = document.createElement('a');
    link.href = card.querySelector('.read').href;
    link.textContent = 'Continue on page ' + p;
    box.replaceChildren(card.querySelector('h2').textContent, link);
    box.hidden = false;
  }
  window.addEventListener('pageshow', () => {resume();filter();});
})();
