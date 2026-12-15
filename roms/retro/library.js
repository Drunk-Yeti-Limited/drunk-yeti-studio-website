'use strict'
const library=document.querySelector('.arcade'),tools=library.querySelector('.arc-tools'),cards=[...library.querySelectorAll('.arc-game')]
const filter=tools.querySelector('input'),consoleSelect=tools.querySelector('select'),dialog=library.querySelector('dialog')
const text=s=>s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g,'').replace('ar3na','arena')
function choose(card,key){
 const select=card.querySelector('select')
 select.value=key
 for(const pane of card.querySelectorAll('.arc-edition'))pane.hidden=pane.dataset.build!==key
 select.hidden=select.options.length<2
 card.classList.add('arc-ready')
}
function show(){
 let n=0
 for(const card of cards){
  card.hidden=!text(card.dataset.text).includes(text(filter.value))
  if(!card.hidden)n++
 }
 tools.querySelector('output').value=n+' game'+(n===1?'':'s')
 document.querySelector('.arc-empty').hidden=n!==0
}
function current(){
 const p=new URLSearchParams(location.search),pick=p.get('edition')
 if([...consoleSelect.options].some(o=>o.value===pick))consoleSelect.value=pick
 for(const card of cards)choose(card,consoleSelect.value)
 const target=document.getElementById(location.hash.slice(1))
 if(target?.classList.contains('arc-game')){
  filter.value='';show();requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))
 }
}
function all(){
 for(const card of cards)choose(card,consoleSelect.value)
 const url=new URL(location.href);url.searchParams.set('edition',consoleSelect.value)
 url.hash='';history.replaceState(null,'',url);show()
}
tools.hidden=false
consoleSelect.onchange=all
filter.oninput=show
tools.querySelector('button').onclick=()=>{filter.value='';consoleSelect.selectedIndex=0;all();filter.focus()}
for(const card of cards){
 const select=card.querySelector('select')
 select.onchange=()=>choose(card,select.value)
}
current()
window.addEventListener('hashchange',current)
library.addEventListener('click',e=>{
 const link=e.target.closest('.arc-shot')
 if(!link||e.ctrlKey||e.metaKey||e.shiftKey||!dialog.showModal)return
 e.preventDefault()
 const img=dialog.querySelector('img')
 img.src=link.href;img.alt=link.querySelector('img').alt
 dialog.querySelector('p').textContent=img.alt
 dialog.showModal()
})
dialog.onclick=e=>{if(e.target===dialog)dialog.close()}
