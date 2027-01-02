'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 let gu=new URLSearchParams(location.search).get('lang')==='gu';
 const button=document.querySelector('#lang'),q=document.querySelector('#v86-search'),status=document.querySelector('#v86-status'),count=document.querySelector('#v86-count'),gp=document.querySelector('#gp-filter'),gpc=document.querySelector('#gp-count');
 const items=[...document.querySelectorAll('[data-item]')];
 function redraw(){
  document.documentElement.lang=gu?'gu':'en'; if(button)button.textContent=gu?'English':'ગુજરાતી';
  if(q){let n=0;const needle=q.value.trim().toLocaleLowerCase();for(const it of items){it.hidden=!(it.textContent.toLocaleLowerCase().includes(needle)&&(!status||status.value==='all'||status.value===it.dataset.status));if(!it.hidden)n++}count.textContent=gu?n+' / '+items.length+' નોંધો':n+' of '+items.length+' entries'}
  if(gp){let n=0;for(const row of document.querySelectorAll('[data-gp]')){row.hidden=gp.value!=='all'&&!row.dataset.gp.split(' ').includes(gp.value);if(!row.hidden)n++}gpc.textContent=gu?n+' કાલ્પનિક ગામ દર્શાવ્યાં':n+' fictional village rows shown'}
 }
 if(button)button.addEventListener('click',()=>{gu=!gu;redraw()});
 if(q)q.addEventListener('input',redraw);if(status)status.addEventListener('change',redraw);if(gp)gp.addEventListener('change',redraw);
 function revealChapter(){const hash=location.hash.slice(1);if(/^chapter-\d{2}$/.test(hash)&&q){const card=document.getElementById(hash);if(card&&card.hidden){q.value="";redraw();}if(card)card.scrollIntoView({block:"start"});}}
 window.addEventListener("hashchange",revealChapter);
 document.querySelectorAll("#chapter-index a").forEach(a=>a.addEventListener("click",()=>{if(q){q.value="";redraw();}}));
 redraw();revealChapter();
});