"use strict";
window.GCOStartClassicAtlas=(D,C)=>{
 const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg', rows=D.rows, districts=D.districts,talukas=D.talukas;
 const land=['Tree cover / વૃક્ષ આવરણ','Shrubland / ઝાડી','Grassland / ઘાસમેદાન','Cropland / ખેતી','Built-up / બાંધકામ','Bare/sparse / ખુલ્લી જમીન','Snow/ice / બરફ','Water / પાણી','Herbaceous wetland / જળપ્લાવિત વિસ્તાર','Mangrove / ચેર','Moss/lichen / શેવાળ'];
 const colors=['#287745','#b89b36','#b8c95b','#c99bce','#bf664b','#b6aaa0','#e6e9ed','#477fbc','#479caa','#087d70','#b8aa65'];
 const palette=['#6aa68e','#e6ad65','#9ab4d7','#d68f83','#bcabd7','#a6ba73','#78baba','#e4c27b','#c5a2a6','#8d9ebd','#c2a76d','#7dbd9b'];
 const coastalNames=new Set(['Kachchh','Morbi','Jamnagar','Devbhumi Dwarka','Porbandar','Junagadh','Gir Somnath','Amreli','Bhavnagar','Ahmedabad','Anand','Vadodara','Bharuch','Surat','Navsari','Valsad']);
 const reg={
 ia:['CRZ-IA / CRZ-IA','#e34f46','crz_ia'],ib:['CRZ-IB / CRZ-IB','#42a4c4','crz_ib'],ii:['CRZ-II / CRZ-II','#9252b9','crz_ii'],iva:['CRZ-IVA / CRZ-IVA','#346cb3','crz_iva'],ivb:['CRZ-IVB / CRZ-IVB','#33b7a9','crz_ivb'],ndz:['No Development Zone / વિકાસ નિષેધ વિસ્તાર','#e2af28','ndz'],buffer:['50 m mangrove buffer / 50 મી ચેર બફર','#167149','mangrove_50m_buffer'],'200500':['200–500 m from HTL / HTLથી 200–500 મી','#c39b52','200_to_500m_htl']};
 const codeToReg=Object.fromEntries(Object.entries(reg).map(([k,v])=>[v[2],k]));
 const byDistrict=new Map(), byTaluka=new Map(),byCode=new Map(), coastalByCode=new Map();
 for(const r of rows){const d=r[2],t=d+'|'+r[3];for(const [m,k] of [[byDistrict,d],[byTaluka,t]]){if(!m.has(k))m.set(k,[]);m.get(k).push(r)}byCode.set(String(r[0]),r)}
 for(const [d,rr] of Object.entries(C.villages))for(const r of rr)coastalByCode.set(d+'|'+r[0],r);
 const agg=rr=>{let a=Array(11).fill(0),n=0;for(const r of rr){if(!Array.isArray(r[5])||r[5].length!==11||!r[5].every(v=>Number.isFinite(v)&&v>=0))continue;n++;r[5].forEach((v,i)=>a[i]+=v)}return{a,n,total:a.reduce((a,b)=>a+b,0)}};
 const agD=new Map([...byDistrict].map(([k,v])=>[k,agg(v)])),agT=new Map([...byTaluka].map(([k,v])=>[k,agg(v)])),all=agg(rows);
 const fmt=(v,d=2)=>Number.isFinite(Number(v))?Number(v).toLocaleString('en-IN',{maximumFractionDigits:d}):'—';
 const el=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
 const svg=(tag,attrs)=>{const e=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs||{}))e.setAttribute(k,v);return e};
 const options=(e,items,first)=>{e.replaceChildren(new Option(first,''),...items.map(v=>new Option(v,v)))};
 const districtNames=Object.keys(districts).sort(), map=$('classic-map'),regions=$('classic-polygons'),outlines=$('classic-boundaries'),regGroup=$('classic-regulatory'),labels=$('classic-map-labels');
 let mode=(document.body?.dataset.atlasMode==='coast'||new URLSearchParams(location.search).get('mode')==='coast')?'coast':'admin',d='',t='',v=null,view=[0,0,700,600],drag=null,moved=false;
 const currentRows=()=>t?byTaluka.get(d+'|'+t)||[]:d?byDistrict.get(d)||[]:rows;
 const getAgg=()=>v?agg([v]):t?agT.get(d+'|'+t)||agg([]):d?agD.get(d)||agg([]):all;
 options($('classic-district'),districtNames,'All Gujarat / સમગ્ર ગુજરાત');
 function refreshTalukas(){options($('classic-taluka'),d?Object.keys(talukas[d]||{}).sort():[],'All talukas / બધા તાલુકા');$('classic-taluka').disabled=!d;$('classic-taluka').value=t}
 const layers=$('classic-layer');layers.replaceChildren(new Option('District / taluka colours / જિલ્લા-તાલુકા રંગ','admin'),new Option('Dominant land cover / મુખ્ય જમીન આવરણ','dominant'),...land.map((s,i)=>new Option(s+' (%)',String(i))));
 for(const [key, r] of Object.entries(reg)){const l=el('label',undefined,'classic-check'),input=el('input');input.type='checkbox';input.checked=true;input.dataset.reg=key;const dot=el('span',undefined,'classic-swatch');dot.style.background=r[1];l.append(input,dot,document.createTextNode(r[0]));$('classic-reg-layers').append(l);input.onchange=()=>draw(false)}
 function setView(x){view=x;map.setAttribute('viewBox',view.join(' '));scaleLabels()}
 function fit(){const b=regions.getBBox();if(!b.width||!b.height){setView([0,0,700,600]);return;}const margin=Math.max(b.width,b.height)*.065;const w=Math.max(b.width+2*margin,15),h=Math.max(b.height+2*margin,15);setView([b.x+b.width/2-w/2,b.y+b.height/2-h/2,w,h])}
 function scaleLabels(){for(const e of labels.children){e.setAttribute('font-size',Math.max(view[2],view[3])*(d?(t?.015:.014):.018));e.style.fontSize=Math.max(view[2],view[3])*(d?(t?.015:.014):.018)+'px';e.style.strokeWidth=Math.max(view[2],view[3])*.002+'px'}}
 function zoom(f){setView([view[0]+view[2]*(1-f)/2,view[1]+view[3]*(1-f)/2,Math.max(view[2]*f,1),Math.max(view[3]*f,1)])}
 function fill(a,i,group,record){if(mode==='coast'){if(!d)return coastalNames.has(group)?Object.hasOwn(C.regulatory,group)?'#148579':'#acd8c6':'#dce4e0';if(t&&record&&$('classic-mangrove').checked&&record[5][9]>0)return'#168b69';return '#d9e6df'}
 const k=layers.value;if(k==='admin')return record?palette[i%palette.length]:palette[i%palette.length];if(!a||!a.total)return'#d7d9d7';if(k==='dominant')return colors[a.a.indexOf(Math.max(...a.a))];const pct=a.a[Number(k)]/a.total;return 'hsl('+[135,40,75,292,16,30,210,211,181,160,54][Number(k)]+' 60% '+(94-56*Math.sqrt(Math.max(0,Math.min(1,pct))))+'%)'}
 function addRegion(path,name,fillColor,click,record){const p=svg('path',{d:path,fill:fillColor,class:'classic-region'+(record&&v&&String(record[0])===String(v[0])?' selected':''),'aria-label':name,tabindex:'0',role:'button'});p.dataset.region=name;if(record)p.dataset.code=String(record[0]);const title=svg('title');title.textContent=name;p.append(title);p.onclick=()=>{if(!moved)click()};p.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();click()}};p.onpointerenter=()=>{$('classic-tip').textContent=name};p.onpointerleave=()=>{$('classic-tip').textContent=''};regions.append(p);return p}
 function showLabel(p,name){const b=p.getBBox();if(!b.width||!b.height)return;const n=svg('text',{x:b.x+b.width/2,y:b.y+b.height/2,'text-anchor':'middle',class:'map-label'});n.textContent=name;labels.append(n)}
 function setDistrict(x){d=x;t='';v=null;sync();draw(true)}
 function setTaluka(x){t=x;v=null;sync();draw(true)}
 function selectVillage(r){d=r[2];t=r[3];v=r;sync();draw(true);const p=regions.querySelector('[data-code="'+String(r[0])+'"]');if(p){const b=p.getBBox(),pad=Math.max(b.width,b.height)*.8+.2;setView([b.x-pad,b.y-pad,b.width+2*pad,b.height+2*pad]);}}
 function sync(){ $('classic-district').value=d;refreshTalukas();$('classic-taluka').value=t; $('classic-matches').hidden=true}
 function legend(){const e=$('classic-legend');e.replaceChildren();const entry=(name,c)=>{const row=el('div',undefined,'classic-legend-line'),sw=el('span',undefined,'classic-swatch');sw.style.background=c;row.append(sw,document.createTextNode(name));e.append(row)};
 if(mode==='coast'){entry('Detailed research overlay / વિગતવાર research','#148579');entry('Coastal directory only / માત્ર યાદી','#acd8c6');entry('Mangrove cover village / ચેર આવરણ','#168b69');return}
 const k=layers.value;if(k==='admin'){e.append(el('p','Colours distinguish administrative groups; not a ranking. / રંગો વહીવટી જૂથો દર્શાવે છે.'));return}if(k==='dominant')land.forEach((n,i)=>entry(n,colors[i]));else for(const pct of [0,25,50,75,100])entry(pct+'%',fill({a:Array.from({length:11},(_,i)=>i===Number(k)?pct:0),total:100},0,''))}
 function draw(refit){regions.replaceChildren();outlines.replaceChildren();regGroup.replaceChildren();labels.replaceChildren();$('classic-tip').textContent='';
 let items=[];
 if(!d)items=districtNames.map((name,i)=>({name,path:districts[name],col:fill(agD.get(name),i,name),action:()=>setDistrict(name)}));
 else if(!t)items=Object.keys(talukas[d]||{}).sort().map((name,i)=>({name,path:talukas[d][name],col:fill(agT.get(d+'|'+name),i,name),action:()=>setTaluka(name)}));
 else items=currentRows().map((r,i)=>({name:r[1]+' · LGD '+r[0],label:r[1],path:r[6],col:fill(agg([r]),i,r[1],r),action:()=>selectVillage(r),r}));
 for(const item of items){const p=addRegion(item.path,item.name,item.col,item.action,item.r);if(mode==='admin'&&!d&&$('classic-coastal-only').checked&&!coastalNames.has(item.name))p.setAttribute('opacity','.24');if(mode==='coast'&&t&&!$('classic-villages').checked)p.setAttribute('fill-opacity','0');if($('classic-labels').checked&&(!t||items.length<=25))showLabel(p,item.label||item.name)}
 if(d)outlines.append(svg('path',{d:districts[d],class:'historic-outline'}));
 if(d&&t&&talukas[d]?.[t])outlines.append(svg('path',{d:talukas[d][t],class:'historic-outline'}));
 if(mode==='coast'){const active=new Set([...document.querySelectorAll('[data-reg]:checked')].map(e=>e.dataset.reg)),target=d?[d]:Object.keys(C.regulatory),joined=new Map();
 for(const name of target)for(const [key,path] of C.regulatory[name]||[]){if(!active.has(key)||!reg[key])continue;const k=name+'|'+key;if(!joined.has(k))joined.set(k,[]);joined.get(k).push(path)}
 for(const [k,parts] of joined){const key=k.split('|')[1];regGroup.append(svg('path',{d:parts.join(''),fill:reg[key][1],class:'regulatory','data-layer':key,'fill-opacity':Number($('classic-opacity').value)/100*.52}))}
 }else regions.setAttribute('fill-opacity',Number($('classic-opacity').value)/100);
 if(mode==='coast')regions.setAttribute('fill-opacity','1');
 $('classic-map-title').textContent=['Gujarat / ગુજરાત',d,t,v?.[1]].filter(Boolean).join(' › ');$('classic-map-subtitle').textContent=t?items.length+' matched village polygons / ગામ પોલિગોન':d?items.length+' taluka groups / તાલુકા જૂથ':items.length+' district groups / જિલ્લા જૂથ';
 $('classic-map-note').textContent=mode==='coast'?'Generalized research overlays; categories overlap. Use official CZMP for legal decisions. / સામાન્યકૃત સંશોધન સ્તરો; કાનૂની ઉપયોગ માટે અધિકૃત CZMP જુઓ.':'Click a district, then taluka, then village. Shapes are earlier simplified village-derived groups, not current certified boundaries. / જિલ્લા, તાલુકા અને ગામ પર દબાવો. હાલની પ્રમાણિત સીમા નથી.';
 legend();details();if(refit)fit();else scaleLabels();
 }
 function metric(container,name,val,color){const row=el('div',undefined,'classic-metric'),left=el('span',name);if(color){const dot=el('span',undefined,'classic-swatch');dot.style.cssText='display:inline-block;margin-right:6px;background:'+color;left.prepend(dot)}row.append(left,el('strong',val));container.append(row)}
 function details(){const title=$('classic-detail-title'), panel=$('classic-detail'),donut=$('classic-donut'),comp=$('classic-composition'),ownership=$('classic-ownership'),coast=$('classic-coast-detail');title.textContent=v?v[1]:t||d||'Gujarat / ગુજરાત';panel.replaceChildren();donut.replaceChildren();comp.replaceChildren();ownership.replaceChildren();coast.replaceChildren();
 const a=getAgg(),card=el('div',undefined,'classic-detail-card');card.append(el('b',fmt(a.total)+' ha'),el('small','Classified land-cover area / વર્ગીકૃત જમીન આવરણ'));panel.append(card);metric(panel,'Matched village records / ગામ નોંધો',fmt(a.n,0));if(v){metric(panel,'LGD historical code / જૂનો LGD કોડ',String(v[0]));metric(panel,'District / જિલ્લો',d);metric(panel,'Taluka / તાલુકો',t);metric(panel,'Archived mapped area / સંગ્રહિત નકશાનું ક્ષેત્રફળ',fmt(v[4])+' ha')}
 if(a.total>0){let accum=0;const stops=[];a.a.forEach((n,i)=>{if(n>0){const start=accum;accum+=100*n/a.total;stops.push(colors[i]+' '+start+'% '+accum+'%')}});const chart=el('div',undefined,'classic-donut-plot');chart.style.background='conic-gradient('+stops.join(',')+')';chart.setAttribute('role','img');chart.setAttribute('aria-label','Land cover composition / જમીન આવરણ');const inner=el('div',undefined,'classic-donut-center');inner.append(el('b',fmt(a.total,0)),el('span','ha · 2021'));chart.append(inner);donut.append(chart)}
 else donut.append(el('p','No classified area / વર્ગીકૃત વિસ્તાર ઉપલબ્ધ નથી'));
 for(const i of Array.from({length:11},(_,i)=>i).sort((i,j)=>a.a[j]-a.a[i])){metric(comp,land[i],fmt(a.a[i])+' ha · '+(a.total?fmt(a.a[i]/a.total*100,1):'—')+'%',colors[i])}
 ownership.append(el('h3','Land tenure / જમીન માલિકી'),el('p','Revenue land, Gram Panchayat land, gauchar and private land: verified ownership areas are not available in this archive. Land cover is not ownership. / મહેસૂલી, પંચાયત, ગૌચર અને ખાનગી જમીનના પ્રમાણિત ક્ષેત્રફળ ઉપલબ્ધ નથી. જમીન આવરણ માલિકી નથી.','classic-unavailable'));
 coast.append(el('h3','Coastal / CRZ evidence · દરિયાકાંઠાના પુરાવા'));
 if(!d){coast.append(el('p','16 coastal district entries; detailed research polygons only in Bhavnagar, Bharuch and Kachchh. / 16 દરિયાકાંઠા જિલ્લા; માત્ર 3માં વિગતવાર સ્તરો.'));return}
 if(!Object.hasOwn(C.regulatory,d)){coast.append(el('p',coastalNames.has(d)?'Coastal district: detailed CRZ geometry unavailable here. This is not evidence of no regulation. / વિગતવાર CRZ સીમા ઉપલબ્ધ નથી.':'Outside the earlier 16-district coastal register. / જૂની દરિયાકાંઠા યાદી બહાર.','classic-unavailable'));return}
 if(v){const r=coastalByCode.get(d+'|'+v[0]);if(!r){coast.append(el('p','No matched coastal village record / મેળ ખાતી નોંધ નથી'));return}metric(coast,'Whole-village mangrove / ગામમાં ચેર',fmt(r[4])+' ha');metric(coast,'Geometry area difference / ભૂમિતિ ક્ષેત્રફળ તફાવત',fmt(r[6])+'%');for(const [k,val] of Object.entries(r[7]||{})){const sty=reg[codeToReg[k]];if(sty)metric(coast,sty[0],fmt(val)+' ha',sty[1])}if(!Object.keys(r[7]||{}).length)coast.append(el('p','No mapped intersection in this source; not legal clearance. / આ સ્ત્રોતમાં મેળ નથી; કાનૂની મંજૂરી નથી.'))}
 else if(t)coast.append(el('p','Select a village for CRZ intersection estimates. No taluka totals calculated. / ગામ પસંદ કરો. તાલુકાનો કુલ વિસ્તાર ગણેલ નથી.'));
 else{coast.append(el('p','Preliminary district CRZ category areas / પ્રાથમિક જિલ્લા CRZ વિસ્તાર'));for(const r of C.area_by_district.filter(r=>r.district===d)){const sty=reg[codeToReg[r.category]];if(sty)metric(coast,sty[0],fmt(r.union_area_ha)+' ha',sty[1])}coast.append(el('h3','2021 mangrove overlap / ચેર આવરણનો મેળ'));for(const r of C.mangrove_overlap.filter(r=>r.district===d)){const sty=reg[codeToReg[r.category]];if(sty)metric(coast,sty[0],fmt(r.mangrove_area_ha)+' ha',sty[1])}}
 coast.append(el('p','Categories overlap; do not sum. Research only. / સ્તરો એકબીજા પર આવે છે; ઉમેરવા નહીં.','classic-unavailable'))
 }
 function setMode(m){mode=m;$('mode-admin').setAttribute('aria-pressed',String(m==='admin'));$('mode-coast').setAttribute('aria-pressed',String(m==='coast'));$('admin-filters').hidden=m==='coast';$('coast-filters').hidden=m!=='coast';$('classic-warning').textContent=m==='coast'?'Preliminary CRZ/NDZ and buffer polygons: 3 districts only. Third-party NCSCM-attributed source; approved CZMP status and redistribution rights unverified. Mangrove colour is a village aggregate, not a raster footprint. / પ્રાથમિક CRZ સ્તરો માત્ર 3 જિલ્લામાં; અધિકૃત CZMP નથી.':'Historical research snapshot: 7 Dec 2026 LGD links; 2021 ESA WorldCover; simplified matched village-derived boundaries. Not a current legal survey. / ઐતિહાસિક સંશોધન; વર્તમાન સત્તાવાર નકશો નથી.';draw(true)}
 $('classic-district').onchange=e=>setDistrict(e.target.value);$('classic-taluka').onchange=e=>setTaluka(e.target.value);
 function search(){const q=$('classic-search').value.trim().toLowerCase();if(!q)return;const exact=byCode.get(q);if(exact){selectVillage(exact);return}const matches=rows.filter(r=>r[1].toLowerCase().includes(q)).slice(0,200);const s=$('classic-matches');s.replaceChildren(new Option(matches.length?'Choose a match / મેળ પસંદ કરો':'No matches / મેળ નથી',''),...matches.map(r=>new Option(r[1]+' · '+r[2]+' / '+r[3],String(r[0]))));s.hidden=false;if(matches.length===1)selectVillage(matches[0])}
 $('classic-find').onclick=search;$('classic-search').onkeydown=e=>{if(e.key==='Enter')search()};$('classic-matches').onchange=e=>{const r=byCode.get(e.target.value);if(r)selectVillage(r)};
 $('classic-reset').onclick=()=>setDistrict('');$('classic-back').onclick=()=>{if(v){v=null;draw(true)}else if(t)setTaluka('');else setDistrict('')};$('classic-plus').onclick=()=>zoom(.8);$('classic-minus').onclick=()=>zoom(1.25);$('classic-fit').onclick=fit;
 $('mode-admin').onclick=()=>setMode('admin');$('mode-coast').onclick=()=>setMode('coast');
 for(const id of ['classic-layer','classic-coastal-only','classic-labels','classic-mangrove','classic-villages'])$(id).onchange=()=>draw(false);
 $('classic-opacity').oninput=()=>{if(mode==='admin')regions.setAttribute('fill-opacity',Number($('classic-opacity').value)/100);else for(const p of regGroup.children)p.setAttribute('fill-opacity',Number($('classic-opacity').value)/100*.52)};
 map.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY<0?.85:1.18)},{passive:false});
 map.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,view:[...view]};moved=false});
 map.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>5)moved=true;if(moved){const rect=map.getBoundingClientRect(),scale=Math.max(drag.view[2]/rect.width,drag.view[3]/rect.height);setView([drag.view[0]-dx*scale,drag.view[1]-dy*scale,drag.view[2],drag.view[3]])}});
 window.addEventListener('pointerup',()=>{drag=null;setTimeout(()=>moved=false,0)});map.addEventListener('pointerleave',()=>{drag=null}); 
 $('classic-counts').textContent=fmt(districtNames.length,0)+' district groups · '+fmt(byTaluka.size,0)+' taluka groups · '+fmt(rows.length,0)+' village records · historical archive';
 $('classic-clear').onclick=()=>location.reload();
 $('classic-gate').hidden=true;$('classic-workspace').hidden=false;sync();setMode(mode);
};
