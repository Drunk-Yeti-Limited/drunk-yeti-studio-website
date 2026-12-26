import {onPhone,selectGames} from '../../core.js?v=10';
import {games} from '../../games.js?v=10';
const frame=document.querySelector('iframe');
const buttons=document.querySelectorAll('button');
const desktop=buttons[buttons.length-1];
desktop.hidden=onPhone(navigator,matchMedia('(hover:none) and (pointer:coarse)').matches);
const link=document.querySelector('#download');
function inventory(touch) {
  const matches=selectGames(games,touch,{order:'az'});
  const body=document.querySelector('tbody');
  body.replaceChildren();
  const device=touch?'mobile':'desktop';
  const online=matches.filter(g=>g.edition==='Online').length;
  document.querySelector('#summary').textContent=matches.length+' studio games on '+device+' · '+online+' online';
  const data=[['Title','Desktop','Mobile','Edition','arcade_game','Arcade URL']];
  for(const g of matches){
    const values=[g.title,g.desktop?'Yes':'No',g.mobile?'Yes':'No',g.edition,g.id];
    const row=body.insertRow(),game=document.createElement('a');
    game.href='/arcade/?game='+encodeURIComponent(g.id);
    game.textContent=g.title;game.target='_blank';game.rel='noopener';
    row.insertCell().append(game);
    for(const value of values.slice(1))row.insertCell().textContent=value;
    data.push([...values,game.href]);
  }
  const csv=data.map(row=>row.map(value=>'"'+value.replaceAll('"','""')+'"').join(',')).join('\r\n');
  if(link.href)URL.revokeObjectURL(link.href);
  link.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
  link.download='drunk-yeti-'+device+'-games.csv';
}
inventory(true);
for (const button of buttons) button.onclick=()=>{
  const [width,height]=button.dataset.size.split(',');
  frame.style.setProperty('--width',width+'px');
  frame.style.setProperty('--height',height+'px');
  for(const b of buttons)b.setAttribute('aria-pressed',String(b===button));
  const next='/arcade/?preview='+(button===desktop?'desktop':'touch')+'&release=10';
  if(next!==frame.getAttribute('src')){inventory(button!==desktop);frame.src=next;}
};
new ResizeObserver(()=>document.querySelector('[role=status]').textContent=frame.clientWidth+' × '+frame.clientHeight).observe(frame);
