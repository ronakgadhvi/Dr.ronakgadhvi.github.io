/* District screening: exact LGD-code join and title-name signals, never project geography. */
(function(root){
"use strict";
const GU={"438":"અમદાવાદ","439":"અમરેલી","440":"આણંદ","441":"બનાસકાંઠા","442":"ભરૂચ","443":"ભાવનગર","444":"ડાંગ","445":"દાહોદ","446":"ગાંધીનગર","447":"જામનગર","448":"જૂનાગઢ","449":"કચ્છ","450":"ખેડા","451":"મહેસાણા","452":"નર્મદા","453":"નવસારી","454":"પંચમહાલ","455":"પાટણ","456":"પોરબંદર","457":"રાજકોટ","458":"સાબરકાંઠા","459":"સુરત","460":"સુરેન્દ્રનગર","461":"વડોદરા","462":"વલસાડ","641":"તાપી","668":"છોટા ઉદેપુર","669":"મહીસાગર","672":"અરવલ્લી","673":"મોરબી","674":"દેવભૂમિ દ્વારકા","675":"ગીર સોમનાથ","676":"બોટાદ","789":"વાવ-થરાદ"};
const CLASSES=[[10,"Tree cover","વૃક્ષ આવરણ","#28734b"],[20,"Shrubland","ઝાડી વિસ્તાર","#c79335"],[30,"Grassland","ઘાસિયા વિસ્તાર","#83a850"],[40,"Cropland","ખેતીની જમીન","#d29560"],[50,"Built-up","બાંધકામ વિસ્તાર","#a65d56"],[60,"Bare / sparse vegetation","ખુલ્લી અથવા ઓછી વનસ્પતિ","#a8a49b"],[70,"Snow and ice","હિમ અને બરફ","#c6d8df"],[80,"Permanent water","કાયમી જળ વિસ્તાર","#4386b9"],[90,"Herbaceous wetland","ઘાસવાળો જળપ્લાવિત વિસ્તાર","#429c98"],[95,"Mangroves","મેન્ગ્રોવ","#178475"],[100,"Moss and lichen","શેવાળ અને લાઇકન","#92965a"]];
// Match the Gujarat registry dashboard's selected district-title dictionary. No city-to-district inference.
const SIGNALS={"439":["Amreli",/\bamreli\b/i],"440":["Anand",/\banand\b/i],"441":["Banaskantha",/\bbanaskantha\b/i],"674":["Devbhumi Dwarka",/\bdevbhoomi\s+dwaraka\b/i],"447":["Jamnagar",/\bjamnagar\b/i],"449":["Kachchh / Kutch",/\b(?:kutc?h|kutcch|kachchh)\b/i],"450":["Kheda",/\bkheda\b/i],"451":["Mehsana",/\bmehsana\b/i],"457":["Rajkot",/\brajkot\b/i],"459":["Surat",/\bsurat\b/i],"460":["Surendranagar",/\bsurendra\s*nagar\b/i]};
const NATURE=new Set(["Afforestation/Reforestation","Sustainable Agriculture","Wetland Restoration"]);
const sum=a=>a.reduce((s,n)=>s+n,0);
const nonnegative=n=>Number.isSafeInteger(n)&&n>=0;
function build(recon,env,reg){
 if(!recon||!env||!reg||env.lgdDate!==recon.directoryDate||env.geometryRetrieved!==recon.geometryRetrieved?.village||env.year!==2021||env.areaUnit!=="centi-hectares"||JSON.stringify(env.classes)!==JSON.stringify(CLASSES.map(c=>c[0])))throw Error("Source vintage or schema mismatch");
 if(!Array.isArray(reg.screenedRecords)||reg.screenedRecords.length!==reg.screenedTitleStats?.records||reg.screenedRecords.some(r=>typeof r.name!=="string"))throw Error("Registry source count mismatch");
 const rows=Object.entries(recon.districts||{}).map(([code,d])=>{
  const g=env.districts?.[code],v=d.village;
  if(!v||!nonnegative(v.directory)||!nonnegative(v.mapped)||v.mapped>v.directory||!g||g.linked!==v.mapped||!nonnegative(g.classified)||g.classified>g.linked||!Array.isArray(g.classHa)||g.classHa.length!==CLASSES.length||g.classHa.some(n=>!nonnegative(n)))throw Error("District source mismatch: "+code);
  const signal=SIGNALS[code],matches=signal?reg.screenedRecords.filter(p=>signal[1].test(p.name)):null;
  const total=sum(g.classHa);
  return {code,name:d.name,gu:GU[code]||d.name,indexed:v.directory,linked:v.mapped,classified:g.classified,coverage:v.directory?100*v.mapped/v.directory:null,totalHa:g.classified&&total?total/100:null,classes:g.classified&&total?g.classHa.map(n=>({ha:n/100,pct:100*n/total})):null,signal:signal?.[0]||null,matched:matches?.length??null,nature:matches?matches.filter(p=>NATURE.has(p.type)).length:null};
 });
 if(rows.length!==recon.districtCount||sum(rows.map(r=>r.indexed))!==recon.indexedRows||sum(rows.map(r=>r.linked))!==recon.layers?.village?.matched||sum(rows.map(r=>r.classified))!==env.state?.classified)throw Error("State linkage totals mismatch");
 const matchedKeys=new Set();for(const p of reg.screenedRecords)if(Object.values(SIGNALS).some(s=>s[1].test(p.name)))matchedKeys.add(p.registry+":"+p.id);
 return {rows:rows.sort((a,b)=>a.name.localeCompare(b.name)),districtCount:rows.length,indexed:recon.indexedRows,linked:recon.layers.village.matched,classified:env.state.classified,registryCount:reg.screenedRecords.length,signalCount:matchedKeys.size,registryCutoff:reg.cutoff,lgdDate:recon.directoryDate,geometryDate:env.geometryRetrieved,year:env.year,source:env.source,attribution:env.attribution};
}
function compare(rows,index,query="",order="area"){const q=query.trim().toLowerCase();return rows.filter(r=>[r.name,r.gu,r.code,r.signal||""].join(" ").toLowerCase().includes(q)).slice().sort((a,b)=>order==="name"?a.name.localeCompare(b.name):order==="coverage"?(b.coverage??-1)-(a.coverage??-1)||a.name.localeCompare(b.name):(b.classes?.[index]?.ha??-1)-(a.classes?.[index]?.ha??-1)||a.name.localeCompare(b.name))}
const api={build,compare,CLASSES,GU,SIGNALS};if(typeof module==="object"&&module.exports)module.exports=api;else root.GCODistrictOpportunity=api;
})(typeof globalThis!=="undefined"?globalThis:this);