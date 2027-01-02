'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const q=id=>document.getElementById(id), sector=q('sector-filter');
 const bindVisibility=(control,attribute)=>{const s=q(control);s.addEventListener('change',()=>document.querySelectorAll('['+attribute+']').forEach(el=>{el.hidden=s.value!=='all'&&s.value!=='both'&&el.getAttribute(attribute)!==s.value;}));};
 bindVisibility('sector-filter','data-sector');bindVisibility('csr-vintage','data-csr-vintage');bindVisibility('energy-view','data-energy');bindVisibility('agri-view','data-agri');bindVisibility('coast-region','data-coast');bindVisibility('carbon-type','data-carbon');
 q('thematic-reset').addEventListener('click',()=>{sector.value='all';sector.dispatchEvent(new Event('change'));});
 document.querySelectorAll('.theme-kpi').forEach(a=>a.addEventListener('click',()=>{const section=document.getElementById(a.hash.slice(1));if(section?.hidden){sector.value='all';sector.dispatchEvent(new Event('change'));}}));
 // District-level CSR facts are historically scoped; missing values must never become zero.
 const tbody=q('csr-rows'),rows=Array.from(tbody.rows), sel=q('csr-district'), search=q('csr-search'), sort=q('csr-sort'), map=q('csr-map'), detail=q('csr-detail'), status=q('csr-status');
 const mk=(tag,text,cls)=>{const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n};
 const svg=(tag,attrs,text)=>{const n=document.createElementNS('http://www.w3.org/2000/svg',tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));if(text)n.textContent=text;return n};
 const norm=s=>s.toLowerCase().replace(/[\s-]/g,''), amount=n=>Number(n).toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2}), x=lon=>54+(lon-69.3)*107,y=lat=>432-(lat-20.3)*96;
 const money=d=>d.csr===''?null:Number(d.csr);
 const missing=d=>d.recordStatus==='new'?'Not separately reported in this historical source / આ ઐતિહાસિક સ્ત્રોતમાં અલગ નોંધ નથી':'Source shows a dash; not zero / સ્ત્રોતમાં ડેશ છે; શૂન્ય નહીં';
 for(const r of rows){const d=r.dataset;const opt=mk('option',d.csrDistrict+' / '+d.gu);opt.value=d.csrDistrict;sel.append(opt);r.querySelector('button').addEventListener('click',()=>choose(d.csrDistrict));}
 const grid=svg('g',{'aria-hidden':'true'});
 for(let lon=70;lon<=74;lon++)grid.append(svg('line',{x1:x(lon),x2:x(lon),y1:24,y2:432,stroke:'#b6d7c8','stroke-dasharray':'4 5'}),svg('text',{x:x(lon),y:451,'text-anchor':'middle','font-size':13,fill:'#38594a'},lon+'°E'));
 for(let lat=21;lat<=24;lat++)grid.append(svg('line',{x1:46,x2:644,y1:y(lat),y2:y(lat),stroke:'#b6d7c8','stroke-dasharray':'4 5'}),svg('text',{x:40,y:y(lat)+4,'text-anchor':'end','font-size':13,fill:'#38594a'},lat+'°N'));
 grid.append(svg('text',{x:644,y:20,'text-anchor':'end','font-size':13,fill:'#38594a'},'N ↑'));map.append(grid);
 const group=svg('g',{});map.append(group);
 const gridTiles=q('csr-tiles'),tilesButton=q('csr-tiles-button'),pointsButton=q('csr-points-button');
 function viewTiles(show){q('csr-tiles-view').hidden=!show;q('csr-points-view').hidden=show;tilesButton.setAttribute('aria-pressed',String(show));pointsButton.setAttribute('aria-pressed',String(!show));}
 tilesButton.addEventListener('click',()=>viewTiles(true));pointsButton.addEventListener('click',()=>viewTiles(false));

 function choose(name){sel.value=name;search.value='';render();}
 function render(){
  const filter=norm(search.value), selected=sel.value;
  const ordered=[...rows].sort((a,b)=>{const da=a.dataset,db=b.dataset,va=money(da),vb=money(db);if(sort.value==='name')return da.csrDistrict.localeCompare(db.csrDistrict);if(va===null&&vb===null)return da.csrDistrict.localeCompare(db.csrDistrict);if(va===null)return 1;if(vb===null)return -1;return sort.value==='desc'?vb-va:va-vb;});
  group.replaceChildren();gridTiles.replaceChildren();let visible=0,known=0,total=0;
  for(const r of ordered){
   const d=r.dataset, match=(!selected||d.csrDistrict===selected)&&(!filter||norm([d.csrDistrict,d.gu,d.alias].join(' ')).includes(filter));
   r.hidden=!match;r.classList.toggle('selected',selected===d.csrDistrict);tbody.append(r);if(!match)continue;
   visible++;const n=money(d);if(n!==null){known++;total+=n;}
   const color=n===null?'#7d8584':n>100?'#a15c27':n>25?'#287d69':'#75b5a1';
   const label=d.csrDistrict+' / '+d.gu+' — '+(n===null?missing(d):'₹'+amount(n)+' crore, FY 2023–24');
   const marker=svg('g',{'class':'marker'+(selected===d.csrDistrict?' selected':''),'data-csr-point':d.csrDistrict,role:'button',tabindex:0,'aria-label':label,transform:'translate('+x(+d.lon)+','+y(+d.lat)+')'});
   marker.append(svg('title',{},label),svg('circle',{r:9,fill:color,stroke:'#fff','stroke-width':1.8}));marker.addEventListener('click',()=>choose(d.csrDistrict));marker.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(d.csrDistrict);sel.focus();}});group.append(marker);
 const tile=mk('button','','district-tile '+(n===null?'unknown':n>100?'high':n>25?'mid':'low'));tile.type='button';tile.setAttribute('aria-label',label);tile.setAttribute('data-tile',d.csrDistrict);
 tile.setAttribute('aria-pressed',String(selected===d.csrDistrict));tile.append(mk('span',d.csrDistrict,'tile-en'),mk('span',d.gu,'tile-gu'),mk('strong',n===null?'—':('₹'+amount(n)+' cr'),'tile-value'));
 tile.addEventListener('click',()=>choose(d.csrDistrict));gridTiles.append(tile);

  }
  status.textContent=visible+' of 34 district names / 34માંથી '+visible+' જિલ્લા · '+known+' with values / નોંધાયેલ · '+(known?'₹'+amount(total)+' crore reported subtotal / નોંધાયેલ પેટાકુલ':'No reported amount / નોંધાયેલ ખર્ચ નથી');
  detail.replaceChildren();const active=rows.find(r=>r.dataset.csrDistrict===selected&&!r.hidden);
  if(active){const d=active.dataset,n=money(d);detail.append(mk('h4',d.csrDistrict+' / '+d.gu),mk('p',n===null?missing(d):'₹'+amount(n)+' crore / કરોડ',n===null?'thematic-missing':'visual-emphasis'),mk('p','FY 2023–24 historical source / ઐતિહાસિક સ્ત્રોત'),mk('p','Data cutoff: 31 Mar 2025 / 31 માર્ચ 2025 સુધી'));const link=mk('a','Parliamentary source / સંસદીય સ્ત્રોત');link.href='https://sansad.in/getFile/loksabhaquestions/annex/187/AU5789_DRpkhS.pdf?source=pqals#page=6';link.rel='noopener noreferrer';detail.append(link);}
  else detail.append(mk('h4',visible?'Select a district / જિલ્લા પસંદ કરો':'No matching district / મેળ ખાતો જિલ્લો નથી'),mk('p',visible?'Select a point, district name or dropdown. / સ્થાનબિંદુ, જિલ્લાનું નામ કે પસંદગી સૂચિ વાપરો.':'Reset the filters. / ફરી સેટ કરો.'));
 }
 search.addEventListener('input',()=>{sel.value='';render();});sel.addEventListener('change',()=>{search.value='';render();});sort.addEventListener('change',render);q('csr-reset').addEventListener('click',()=>{sel.value='';search.value='';sort.value='name';render();});render();
});
