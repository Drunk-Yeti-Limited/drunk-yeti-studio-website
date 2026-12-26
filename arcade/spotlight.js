import {icon} from './icons.js';

// Keep artwork and descriptions tied to the builds in the live catalog.
const picks = [
  ['yeti-brawl','Ice Ring 3D','Jump, guard and knock your rivals off the ice in a frozen mountaintop arena.','/arcade/ice-ring.webp'],
  ['moly-bart-skid-the-lost-spring','The Lost Spring','Follow three little friends on a journey to bring their river back to life.','/assets/studio/moly-bart-skid-the-heart-under-the-mountain.webp'],
  ['ar3na','Online arena','Pick your gear and join the fight across four waterfront districts in the Concourse.','/assets/studio/ar3na-world-tour.webp'],
  ['hexfold','Card table','Try a six-suit deck at the Hexfold table. Play a hand right in your browser.','/assets/studio/hexfold.webp']
];
export function spotlight(node,games,link,update) {
  const slides=picks.filter(([id])=>games.some(g=>g.id===id));
  if(!slides.length)return ()=>{};
  const find=s=>node.querySelector(s);
  const select=find('.slide-select');
  let index=0;
  for(const [i,[id]] of slides.entries()){
    const el=document.createElement('button');
    el.type='button';
    el.setAttribute('aria-label','Show '+games.find(g=>g.id===id).title);
    el.onclick=()=>show(i);
    select.append(el);
  }
  function show(next) {
    index=(next+slides.length)%slides.length;
    const [id,label,copy,art]=slides[index];
    const game=games.find(g=>g.id===id);
    const title=game.title.split(':')[0];
    node.dataset.pick=id;
    const image=find('.feature-art');
    if(image.getAttribute('src')!==art)image.src=art;
    find('h1').textContent=title;
    find('.feature-label').textContent=label;
    find('.feature-copy').textContent=copy;
    find('[data-action]').dataset.id=id;
    find('a.primary').href=link(game);
    find('a.primary').setAttribute('aria-label','Play '+game.title);
    Array.from(select.children).forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)));
    update();
  }
  for(const delta of [-1,1]){
    const b=find('[data-slide="'+delta+'"]');
    b.innerHTML=icon('back');b.onclick=()=>show(index+delta);
  }
  node.addEventListener('keydown',event=>{
    if(['ArrowLeft','ArrowRight'].includes(event.key)){
      event.preventDefault();show(index+(event.key==='ArrowLeft'?-1:1));
      if(select.contains(event.target))select.children[index].focus();
    }
  });
  let start;
  node.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null;},{passive:true});
  node.addEventListener('touchend',e=>{
    if(!start)return;
    const dx=e.changedTouches[0].clientX-start.clientX;
    const dy=e.changedTouches[0].clientY-start.clientY;
    if(Math.abs(dx)>55 && Math.abs(dx)>Math.abs(dy)*2)show(index+(dx>0?-1:1));
    start=null;
  },{passive:true});
  show(0);
  return ()=>{find('a.primary').href=link(games.find(g=>g.id===slides[index][0]));};
}
