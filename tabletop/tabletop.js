(() => {
  const grid = document.getElementById('tt-card-grid');
  if (!grid) return;
  const cards = [...grid.querySelectorAll('.tt-card')];
  const search = document.getElementById('tt-search');
  const world = document.getElementById('tt-world');
  const count = document.getElementById('tt-count');
  const render = () => {
    const query = search.value.trim().toLowerCase();
    const selectedWorld = world.value;
    let visible = 0;
    for (const card of cards) {
      const matches = (!query || card.dataset.search.includes(query)) && (!selectedWorld || card.dataset.world === selectedWorld);
      card.hidden = !matches;
      if (matches) visible += 1;
    }
    count.textContent = `Showing ${visible} of ${cards.length} cards`;
  };
  search.addEventListener('input', render);
  world.addEventListener('change', render);
})();
