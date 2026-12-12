(() => {
  const query = document.querySelector('#dy-query');
  if (query) {
    const label = query.closest('label');
    const status = label.querySelector('[role=status]');
    const normalize = text => text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
    const items = Array.from(document.querySelectorAll('.dy-entries li'), node =>
      ({node, text: normalize(node.dataset.terms + ' ' + node.textContent)}));
    function filter() {
      const words = normalize(query.value.trim()).split(/\s+/);
      let shown = 0;
      for (const {node, text} of items) {
        node.hidden = !words.every(word => text.includes(word));
        if (!node.hidden) shown++;
      }
      status.textContent = shown ? shown + ' of ' + items.length + ' items' : 'No matches. Try a different name or clear your search.';
    }
    query.addEventListener('input', filter);
    window.addEventListener('pageshow', filter);
    label.hidden = false;
    filter();
  }

  const tabs = document.querySelector('.dy-tabs');
  if (!tabs) return;
  const buttons = [...tabs.querySelectorAll('button')];
  const figureOf = button => document.getElementById(button.getAttribute('aria-controls'));
  function show(button) {
    for (const control of buttons) {
      control.setAttribute('aria-pressed', String(control === button));
      figureOf(control).hidden = control !== button;
    }
    const view = figureOf(button);
    const controls = view.querySelector('.dy-rotation');
    if (controls && controls.hidden) enableTurn(view, controls);
  }
  buttons.forEach(button => button.addEventListener('click', () => show(button)));
  tabs.hidden = buttons.length < 2;
  show(buttons[0]);

  // Fetch only when a visitor opens a rotating view. Keep the last loaded frame visible.
  function enableTurn(view, controls) {
    const stage = view.querySelector('.dy-stage');
    const pic = stage.querySelector('img');
    const range = controls.querySelector('input');
    const output = controls.querySelector('output');
    const count = Number(range.max) + 1;
    const source = pic.src;
    const frames = new Map();
    let target = 0;
    function load(i) {
      if (!frames.has(i)) {
        const next = new Image();
        next.onload = () => { if (target === i) pic.src = next.src; };
        next.onerror = () => frames.delete(i);
        next.src = source.replace('turn-00.webp', 'turn-' + String(i).padStart(2, '0') + '.webp');
        frames.set(i, next);
      }
      return frames.get(i);
    }
    function turn(index) {
      target = ((index % count) + count) % count;
      range.value = target;
      output.value = Math.round(target * 360 / count) + '°';
      range.setAttribute('aria-valuetext', output.value);
      const frame = load(target);
      if (frame.complete && frame.naturalWidth) pic.src = frame.src;
      load((target + 1) % count);
      load((target + count - 1) % count);
    }
    range.addEventListener('input', () => turn(Number(range.value)));
    let drag;
    stage.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.button !== 0) return;
      stage.setPointerCapture(event.pointerId);
      drag = {id: event.pointerId, x: event.clientX, frame: target};
    });
    stage.addEventListener('pointermove', event => {
      if (drag?.id !== event.pointerId) return;
      turn(drag.frame + Math.round((event.clientX - drag.x) * count / stage.clientWidth));
    });
    stage.addEventListener('lostpointercapture', () => { drag = null; });
    stage.classList.add('can-turn');
    controls.hidden = false;
    turn(0);
  }
})();
