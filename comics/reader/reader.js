'use strict';
const el = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const studio = location.pathname.includes('/comics/');
document.documentElement.dataset.site = studio ? 'studio' : 'portfolio';
const library = studio ? '/comics/' : '/books/';
el('library').href = library;
const getJSON = async url => {
  const response = await fetch(url);
  if (!response.ok) throw Error(url);
  return response.json();
};
const saved = key => { try { return localStorage.getItem(key); } catch { return null; } };
const store = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
const statusLine = el('status'), surface = el('surface'), paper = el('paper');
const wide = matchMedia('(min-width:851px)'), reduced = matchMedia('(prefers-reduced-motion:reduce)');
const id = params.get('book');
async function openBook() {
  const editions = await getJSON('editions.json');
  const book = editions.find(b => b.id === id);
  if (!book) { location.replace(library); return; }
  const {title, game, pages} = book;
  el('title').textContent = title;
  document.title = title + ' | Reader';
  if (game) { el('game').href = game; el('game').hidden = false; }
  const prose = book.text ? await getJSON('text/' + id + '.json') : null;
  if (prose) {
    document.body.classList.add('prose');
    const toc = document.createElement('select');
    toc.setAttribute('aria-label','Chapter');
    toc.add(new Option('Chapters',''));
    for (const [p,heading] of prose.contents) toc.add(new Option(heading,p));
    toc.onchange = () => { if (toc.value) { show(Number(toc.value)); toc.value = ''; } };
    el('spread').before(toc);
    el('zoom').textContent = 'A+';
    document.querySelector('.hint').textContent = 'Scroll to read. Swipe or use arrow keys to turn pages. Use A+ for larger text.';
  }
  const key = 'portfolio-reader:' + id;
  const pageSelect = el('page'), bar = el('progress');
  for (let i = 1; i <= pages; i++) pageSelect.add(new Option(i, i));
  bar.max = pages;
  el('total').textContent = 'of ' + pages;
  const packs = new Map();
  const index = studio && !book.direct ? await getJSON('page-index.json') : null;
  async function imageFor(number) {
    if (prose) {
      const block = document.createElement('article');
      const isHeading = prose.contents.some(([p]) => p === number);
      prose.pages[number-1].forEach((text,i) => {
        const paragraph = document.createElement(isHeading && !i ? 'h2' : 'p');
        paragraph.textContent = text;
        block.append(paragraph);
      });
      return block;
    }
    const img = new Image();
    img.alt = title + ', page ' + number;
    let blobURL;
    if (index) {
      const [file, offset, length] = index[id + '/' + number + '.webp'];
      if (!packs.has(file)) {
        if (packs.size >= 4) packs.delete(packs.keys().next().value);
        const request = fetch('packs/' + file).then(r => {
          if (!r.ok) throw Error(file);
          return r.arrayBuffer();
        });
        packs.set(file, request);
        request.catch(() => packs.delete(file));
      }
      const bytes = await packs.get(file);
      blobURL = URL.createObjectURL(new Blob([bytes.slice(offset, offset + length)], {type:'image/webp'}));
    }
    img.src = blobURL || 'pages/' + id + '/' + number + '.webp';
    try { await img.decode(); } finally { if (blobURL) URL.revokeObjectURL(blobURL); }
    return img;
  }
  let page = 0, target = 1, serial = 0, spread = saved('two-pages') === 'true';
  const dual = () => !prose && wide.matches && spread;
  const step = () => dual() ? 2 : 1;
  const align = n => dual() && n > 1 ? n - n % 2 : n;
  function zoom(value) {
    if (prose) {
      surface.classList.toggle('large',value);
      el('zoom').setAttribute('aria-pressed',String(value));
      el('zoom').textContent = value ? 'A−' : 'A+';
      return;
    }
    surface.classList.toggle('zoom',value);
    el('zoom').setAttribute('aria-pressed',String(value));
    el('zoom').textContent = value ? 'Fit' : 'Zoom';
    surface.scrollTo(value ? (surface.scrollWidth - surface.clientWidth) / 2 : 0, 0);
  }
  function turn(old, reverse, box) {
    if (!old || !box || reduced.matches || !old.animate) return;
    old.className = 'turn' + (reverse ? ' reverse' : '');
    Object.assign(old.style,box);
    paper.append(old);
    const rotation = reverse ? 1 : -1;
    const animation = old.animate([
      {transform:'rotateY(0)',filter:'brightness(1)',opacity:1},
      {transform:'rotateY(' + rotation*56 + 'deg)',filter:'brightness(.74)',opacity:1,offset:.65},
      {transform:'rotateY(' + rotation*94 + 'deg)',filter:'brightness(.52)',opacity:0}
    ], {duration:395,easing:'cubic-bezier(.29,.53,.22,1)'});
    animation.onfinish = () => old.remove();
  }
  async function show(n, animate = true) {
    const request = ++serial;
    target = align(Math.max(1, Math.min(pages, Math.floor(Number(n)) || 1)));
    const pair = dual() && target > 1 && target < pages;
    const reverse = target < page;
    const start = target;
    el('retry').hidden = true;
    statusLine.textContent = '';
    const timer = setTimeout(() => {
      if (request === serial) statusLine.textContent = 'Loading page ' + start + '…';
    },350);
    try {
      const images = await Promise.all((pair ? [start,start+1] : [start]).map(imageFor));
      if (request !== serial) return;
      const old = [...paper.querySelectorAll('img:not(.turn),article:not(.turn)')].at(reverse ? 0 : -1);
      const box = old && animate && !surface.classList.contains('zoom') && page !== start ?
        {width:old.offsetWidth+'px',height:old.offsetHeight+'px',left:old.offsetLeft+'px',
          top:old.offsetTop+'px',maxWidth:'none',maxHeight:'none'} : null;
      if (!prose) zoom(false);
      paper.replaceChildren(...images);
      surface.scrollTo(0,0);
      paper.classList.toggle('pair',pair);
      turn(old,reverse,box);
      page = start;
      const last = pair ? page+1 : page;
      pageSelect.value = bar.value = page;
      el('previous').disabled = page === 1;
      el('next').disabled = last >= pages;
      el('total').textContent = (pair ? '–' + last + ' ' : '') + 'of ' + pages;
      statusLine.textContent = '';
      params.set('page',page);
      history.replaceState(null,'','?' + params);
      store(key,page);
      store('last-edition',id);
      if (!prose && !index && last < pages && !navigator.connection?.saveData) {
        const upcoming = new Image();
        upcoming.src = 'pages/' + id + '/' + (last + 1) + '.webp';
      }
    } catch {
      if (request !== serial) return;
      statusLine.textContent = 'Couldn’t load page ' + start + '.';
      el('retry').hidden = false;
      if (page) pageSelect.value = bar.value = page;
    } finally { clearTimeout(timer); }
  }
  const jump = dir => {
    const to = dir > 0 ? (target === 1 ? 2 : target + step()) : Math.max(1,target-step());
    if (to <= pages && to !== target) show(to);
  };
  el('retry').onclick = () => show(target);
  el('next').onclick = () => jump(1);
  el('previous').onclick = () => jump(-1);
  pageSelect.onchange = () => show(pageSelect.value);
  bar.oninput = () => {pageSelect.value = bar.value;};
  bar.onchange = () => show(bar.value);
  el('zoom').onclick = () => zoom(!surface.classList.contains(prose ? 'large' : 'zoom'));
  el('spread').setAttribute('aria-pressed',String(spread));
  el('spread').onclick = () => {
    spread = !spread;
    store('two-pages',spread);
    el('spread').setAttribute('aria-pressed',String(spread));
    show(target,false);
  };
  wide.addEventListener('change',() => show(target,false));
  if (document.fullscreenEnabled) {
    el('full').hidden = false;
    el('full').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    document.onfullscreenchange = () => {el('full').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen';};
  }
  document.addEventListener('keydown',event => {
    if (event.target.matches('select,input') || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'Escape') zoom(false);
    if (surface.classList.contains('zoom')) return;
    if (['ArrowRight','ArrowLeft','Home','End','PageDown','PageUp'].includes(event.key)) {
      event.preventDefault();
      if (event.key === 'Home') show(1);
      else if (event.key === 'End') show(pages);
      else jump(['ArrowRight','PageDown'].includes(event.key) ? 1 : -1);
    }
  });
  let start, lastSwipe = -1000;
  surface.addEventListener('touchstart',e => {
    start = e.touches.length === 1 && !surface.classList.contains('zoom') ? e.touches[0] : null;
  }, {passive:true});
  surface.addEventListener('touchcancel',() => {start=null;});
  surface.addEventListener('touchend',e => {
    if (!start || e.touches.length) return;
    const end=e.changedTouches[0], dx=end.clientX-start.clientX, dy=end.clientY-start.clientY;
    start = null;
    if (Math.abs(dx)>45 && Math.abs(dx)>1.5*Math.abs(dy)) {
      lastSwipe = performance.now();
      jump(dx<0 ? 1 : -1);
    }
  }, {passive:true});
  paper.onclick = e => {
    if (e.target.matches('img') && performance.now()-lastSwipe>420) el('zoom').click();
  };
  document.querySelector('nav').hidden = el('zoom').hidden = el('spread').hidden = false;
  if (prose) el('spread').hidden = true;
  show(parseInt(params.get('page') || saved(key),10) || 1,false);
}
openBook().catch(() => {
  el('title').textContent = 'Reader';
  statusLine.textContent = 'The library could not load.';
  el('retry').hidden = false;
  el('retry').onclick = () => location.reload();
});
