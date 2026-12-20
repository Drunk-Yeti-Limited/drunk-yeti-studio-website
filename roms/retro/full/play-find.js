'use strict';
(() => {
 const form=document.querySelector('.cart .finder');
 const cards=Array.from(document.querySelectorAll('.cart .shelf article'));
 const [search,local]=form.querySelectorAll('input');
 const listing=cards.map(card=>[card,card.querySelector('div').textContent.toLowerCase()]);
 function apply(){
  const terms=search.value.trim().toLowerCase().split(/\s+/);
  let count=0;
  for(const [card,text] of listing){
   card.hidden=(local.checked && card.dataset.local!=='1')||terms.some(t=>!text.includes(t));
   if(!card.hidden)count++;
  }
  form.querySelector('output').textContent=count?count+' of '+cards.length+' games':'No matches. Try another title or clear a filter.';
 }
 form.hidden=false;
 form.addEventListener('input',apply);
 addEventListener('pageshow',apply);
 apply();
})();
