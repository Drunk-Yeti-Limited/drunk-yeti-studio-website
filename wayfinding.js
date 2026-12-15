(() => {
  const menu = document.querySelector('.dy-menu');
  if (menu) {
    const dismiss = e => {
      if (menu.open && (!menu.contains(e.target) || e.target.closest('a'))) menu.open = false;
    };
    document.addEventListener('click', dismiss);
    document.addEventListener('focusin', dismiss);
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.open) {
        menu.open = false;
        menu.querySelector('summary').focus();
      }
      if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey &&
          !e.target.closest('input, textarea, select, [contenteditable], dialog, canvas, video') &&
          !document.querySelector('dialog[open]')) {
        e.preventDefault();
        const input = document.querySelector('#site-query, .dy-directory input');
        if (input) input.focus();
        else window.location.assign('/search/');
      }
    });
  }
  const normalize = text => text.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  function filterList(field, items, status, groups = []) {
    const entries = [...items].map(node => [node, normalize(node.textContent)]);
    function update() {
      const words = normalize(field.value).split(' ');
      let count = 0;
      for (const [node, text] of entries) {
        node.hidden = !words.every(word => text.includes(word));
        if (!node.hidden) count++;
      }
      for (const section of groups) section.hidden = !section.querySelector('li:not([hidden])');
      status.textContent = count ? count+' of '+entries.length+' shown' : 'No matches. Try a shorter search.';
    }
    field.addEventListener('input', update);
    update();
  }
  const directory=document.querySelector('.dy-directory');
  if (directory && directory.querySelector('#dy-total')) {
    const field=directory.querySelector('input');
    filterList(field, directory.querySelectorAll('li'), directory.querySelector('[role=status]'),directory.querySelectorAll('[data-dy-section]'));
    directory.querySelector('.dy-jumps').addEventListener('click',e=>{
      if(e.target.closest('a')){field.value='';field.dispatchEvent(new Event('input'));}
    });
  }
  const filter=document.querySelector('[data-dy-filter]');
  if (filter) {
    filter.hidden=false;
    filterList(filter.querySelector('input'),document.querySelectorAll('main > .grid > article'),filter.querySelector('output'));
  }
  const gallery = document.querySelector('.rm-grid');
  if (!gallery || typeof HTMLDialogElement === 'undefined') return;
  const galleryLinks = [...gallery.querySelectorAll('figure > a')];
  const viewer = document.createElement('dialog');
  viewer.className='rm-view';
  viewer.setAttribute('aria-label','Retro Maker screenshots');
  viewer.innerHTML='<div><button data-prev aria-label="Previous image">←</button><strong aria-live="polite"></strong><button data-next aria-label="Next image">→</button><button data-close>Close</button></div><img alt="">';
  document.body.append(viewer);
  let current=0;
  function show(i) {
    current=(i+galleryLinks.length)%galleryLinks.length;
    const link=galleryLinks[current];
    const image=viewer.querySelector('img');
    image.src=link.href;
    image.alt=link.querySelector('img').alt;
    viewer.querySelector('strong').textContent=(current+1)+' / '+galleryLinks.length+' · '+link.closest('figure').querySelector('h3').textContent;
  }
  galleryLinks.forEach((link,i)=>link.addEventListener('click',e=>{
    if (e.ctrlKey||e.metaKey||e.shiftKey||e.altKey) return;
    e.preventDefault();show(i);viewer.showModal();
  }));
  viewer.querySelector('[data-next]').onclick=()=>show(current+1);
  viewer.querySelector('[data-prev]').onclick=()=>show(current-1);
  viewer.querySelector('[data-close]').onclick=()=>viewer.close();
  viewer.onkeydown=e=>{
    if(e.key==='ArrowRight')show(current+1);
    if(e.key==='ArrowLeft')show(current-1);
  };
})();
