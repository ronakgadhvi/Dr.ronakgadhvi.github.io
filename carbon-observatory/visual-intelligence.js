'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const q=id=>document.getElementById(id), tbody=q('district-rows'), select=q('district-select'), search=q('district-search'), sort=q('district-sort'), map=q('district-map'), detail=q('district-detail'), status=q('district-status'), theme=q('visual-theme');
 const rows=Array.from(tbody.rows), number=n=>Number(n).toLocaleString('en-IN'), norm=s=>s.toLowerCase().replace(/[\s-]/g,'');
 const mk=(tag,text,cls)=>{const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n};
 const svg=(tag,attrs,text)=>{const el=document.createElementNS('http://www.w3.org/2000/svg',tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,String(v)));if(text)el.textContent=text;return el};
 const x=lon=>54+(lon-69.3)*107, y=lat=>432-(lat-20.3)*96;
 let selected='';
 for(const r of rows){const d=r.dataset;const opt=mk('option',d.district+' / '+d.gu);opt.value=d.district;select.append(opt);r.querySelector('button').addEventListener('click',()=>choose(d.district));}
 const grid=svg('g',{'aria-hidden':'true'});
 for(let lon=70;lon<=74;lon++){grid.append(svg('line',{x1:x(lon),x2:x(lon),y1:24,y2:432,stroke:'#b6d7c8','stroke-dasharray':'4 5'}),svg('text',{x:x(lon),y:451,'text-anchor':'middle','font-size':13,fill:'#38594a'},lon+'°E'));}
 for(let lat=21;lat<=24;lat++){grid.append(svg('line',{x1:46,x2:644,y1:y(lat),y2:y(lat),stroke:'#b6d7c8','stroke-dasharray':'4 5'}),svg('text',{x:40,y:y(lat)+4,'text-anchor':'end','font-size':13,fill:'#38594a'},lat+'°N'));}
 grid.append(svg('text',{x:644,y:20,'text-anchor':'end','font-size':13,fill:'#38594a'},'N ↑'));
 map.append(grid);
 const group=svg('g',{});map.append(group);
 const gridTiles=q('district-tiles'),tilesButton=q('district-tiles-button'),pointsButton=q('district-points-button');
 function viewTiles(show){q('district-tiles-view').hidden=!show;q('district-points-view').hidden=show;tilesButton.setAttribute('aria-pressed',String(show));pointsButton.setAttribute('aria-pressed',String(!show));}
 tilesButton.addEventListener('click',()=>viewTiles(true));pointsButton.addEventListener('click',()=>viewTiles(false));

 function choose(name){selected=name;select.value=name;search.value='';render();}
 function render(){
  const query=norm(search.value), district=select.value;selected=district;
  const ordered=[...rows].sort((a,b)=>sort.value==='desc'?+b.dataset.count-+a.dataset.count:sort.value==='asc'?+a.dataset.count-+b.dataset.count:a.dataset.district.localeCompare(b.dataset.district));
  let count=0,total=0;group.replaceChildren();gridTiles.replaceChildren();
  for(const r of ordered){
   const d=r.dataset,match=(!district||d.district===district)&&(!query||norm([d.district,d.gu,d.town,d.townGu,d.alias].join(' ')).includes(query));
   r.hidden=!match;r.classList.toggle('selected',selected===d.district);tbody.append(r);
   if(!match)continue;
   count++;total+=+d.count;
   const n=+d.count, color=n>700?'#a15c27':n>400?'#287d69':'#75b5a1';
   const marker=svg('g',{'class':'marker'+(selected===d.district?' selected':''),'data-point':d.district,role:'button',tabindex:0,'aria-label':d.district+' / '+d.gu+' — '+number(n)+' village records',transform:'translate('+x(+d.lon)+','+y(+d.lat)+')'});
   marker.append(svg('title',{},d.district+' / '+d.gu+' · '+number(n)+' records'),svg('circle',{r:9,fill:color,stroke:'#fff','stroke-width':1.8}));
   marker.addEventListener('click',()=>choose(d.district));marker.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(d.district);select.focus();}});
   group.append(marker);
 const tile=mk('button','','district-tile '+(n>700?'high':n>400?'mid':'low'));tile.type='button';tile.setAttribute('aria-label',d.district+' / '+d.gu+' — '+number(n)+' village records');tile.setAttribute('data-tile',d.district);
 tile.setAttribute('aria-pressed',String(selected===d.district));tile.append(mk('span',d.district,'tile-en'),mk('span',d.gu,'tile-gu'),mk('strong',number(n),'tile-value'));
 tile.addEventListener('click',()=>choose(d.district));gridTiles.append(tile);

  }
  status.textContent=count+' of 34 districts / 34માંથી '+count+' જિલ્લા · '+number(total)+' village records / ગામ નોંધો';
  const active=rows.find(r=>r.dataset.district===selected&&!r.hidden);
  detail.replaceChildren();
  if(active){
   const d=active.dataset, n=+d.count;
   detail.append(mk('h3',d.district+' / '+d.gu),mk('p',d.town+' / '+d.townGu),mk('p',number(n),'visual-emphasis'),mk('p','LGD village records / LGD ગામ નોંધો'),mk('p',(100*n/19205).toFixed(2)+'% of statewide LGD records / રાજ્યની LGD નોંધોનો હિસ્સો'),mk('p','29 Dec 2026 / 29 ડિસેમ્બર 2026'),active.querySelector('td:last-child a').cloneNode(true));
  }else{
   detail.append(mk('h3',count?'Select a district / જિલ્લા પસંદ કરો':'No matching district / મેળ ખાતો જિલ્લો નથી'),mk('p',count?'Choose a town point, district name or dropdown. / નગર સ્થાનબિંદુ, જિલ્લાનું નામ અથવા પસંદગી સૂચિ વાપરો.':'Reset filters to see all districts. / બધા જિલ્લા માટે ફરી સેટ કરો.'));
  }
 }
 search.addEventListener('input',()=>{select.value='';render();});select.addEventListener('change',()=>{search.value='';render();});sort.addEventListener('change',render);q('district-reset').addEventListener('click',()=>{search.value='';select.value='';sort.value='name';render();});
 theme.addEventListener('change',()=>document.querySelectorAll('[data-theme]').forEach(s=>{s.hidden=theme.value!=='all'&&s.dataset.theme!==theme.value;}));
 render();
});
