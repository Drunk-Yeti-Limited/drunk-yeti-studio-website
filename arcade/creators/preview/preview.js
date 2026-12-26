import {onPhone} from '../../core.js';
const frame=document.querySelector('iframe');
const buttons=document.querySelectorAll('button');
const desktop=buttons[buttons.length-1];
desktop.hidden=onPhone(navigator,matchMedia('(hover:none) and (pointer:coarse)').matches);
for (const button of buttons) button.onclick=()=>{
  const [width,height]=button.dataset.size.split(',');
  frame.style.setProperty('--width',width+'px');
  frame.style.setProperty('--height',height+'px');
  for(const b of buttons)b.setAttribute('aria-pressed',String(b===button));
  const next='/arcade/?preview='+(button===desktop?'desktop':'touch');
  if(next!==frame.getAttribute('src'))frame.src=next;
};
new ResizeObserver(()=>document.querySelector('[role=status]').textContent=frame.clientWidth+' × '+frame.clientHeight).observe(frame);
