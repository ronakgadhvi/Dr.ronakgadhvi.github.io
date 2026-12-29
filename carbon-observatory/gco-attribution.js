/* GCO attribution and download policy. No network, tracking, storage or personal identifiers. */
(function(root){
  'use strict';
  const VERSION='V8 development preview';
  const BASE='https://ronakgadhvi.github.io/Dr.ronakgadhvi.github.io/carbon-observatory/';
  const BRAND='Gujarat Carbon Observatory (GCO) / ગુજરાત કાર્બન ઓબ્ઝર્વેટરી';
  const RIGHTS='GCO attribution identifies the preparation and presentation, not ownership of underlying data or visitor-entered information. Retain the original source credits, licences and limitations. / GCO ઉલ્લેખ તૈયારી અને રજૂઆત દર્શાવે છે, મૂળ ડેટા કે મુલાકાતીએ દાખલ કરેલી માહિતીની માલિકી નહીં. મૂળ સ્ત્રોતના ઉલ્લેખ, લાઇસન્સ અને મર્યાદા જાળવો.';
  const REF={
    'chapter-05.html':['IPCC 2019 Refinement, volume 4: https://www.ipcc-nggip.iges.or.jp/public/2019rf/vol4.html'],
    'chapter-06.html':['IPCC 2006 Guidelines: https://www.ipcc-nggip.iges.or.jp/public/2006gl/','Bureau of Energy Efficiency, official programme information: https://beeindia.gov.in/'],
    'chapter-09.html':['MoEFCC official legal information: https://moef.gov.in/','Bureau of Energy Efficiency: https://beeindia.gov.in/'],
    'chapter-12.html':['IPCC 2006 Guidelines, volume 4: https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol4.html'],
    'chapter-13.html':['IPCC Wetlands Supplement: https://www.ipcc-nggip.iges.or.jp/public/wetlands/'],
    'chapter-14.html':['IPCC 2006 Guidelines, volume 4: https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol4.html','IPCC Wetlands Supplement: https://www.ipcc-nggip.iges.or.jp/public/wetlands/'],
    'chapter-15.html':['IPCC 2019 Refinement, volume 4: https://www.ipcc-nggip.iges.or.jp/public/2019rf/vol4.html'],
    'chapter-16.html':['IPCC 2006 Guidelines, volume 2: https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol2.html','GHG Protocol Corporate Standard: https://ghgprotocol.org/corporate-standard'],
    'blue-carbon-screening.html':['Bureau of Energy Efficiency: https://beeindia.gov.in/','MoEFCC: https://moef.gov.in/'],
    'documentation-toolkit.html':['Original GCO blank prompts; not an official form. / GCOના મૂળ ખાલી સૂચનો; અધિકૃત ફોર્મ નહીં.'],
    'policy.html':['Source titles and URLs are listed per bibliography row. / દરેક સંદર્ભ પંક્તિમાં મૂળ સ્ત્રોત અને સરનામું છે.']
  };
  const LIMIT='Educational or preliminary material; not certification, legal approval or assured credit issuance. / શૈક્ષણિક અથવા પ્રારંભિક સામગ્રી; પ્રમાણન, કાનૂની મંજૂરી કે ક્રેડિટ જારી થવાની ખાતરી નથી.';
  function info(title,path,when=new Date()){
    const safe=/^[a-zA-Z0-9_-]+\.html$/.test(path||'')?path:'index.html';
    const page=BASE+safe;
    return {publisher:BRAND,title:String(title||'GCO resource'),version:VERSION,generated_utc:when.toISOString(),page,preferred_citation:'Gujarat Carbon Observatory (GCO). ('+when.getUTCFullYear()+'). '+String(title||'GCO resource')+'. '+VERSION+'. '+page+' (accessed '+when.toISOString().slice(0,10)+').',source_rights_policy:BASE+'data-rights.html',reference_context:REF[safe]||['See original source references and limitations on the cited GCO page. / ઉલ્લેખિત GCO પાનાં પર મૂળ સ્ત્રોત અને મર્યાદા જુઓ.'],rights:RIGHTS,limitations:LIMIT};
  }
  function current(){return info(document.title.split(' | ')[0],location.pathname.split('/').pop());}
  function text(payload,meta){
    // A readable repeated attribution, not a claim of ownership or an unremovable DRM layer.
    const lead=[meta.publisher,meta.title,meta.version+' · '+meta.generated_utc,'Recommended citation / સૂચિત સંદર્ભ: '+meta.preferred_citation,meta.rights,meta.limitations,'Reference context / સ્ત્રોત સંદર્ભ: '+meta.reference_context.join(' · '),'Source rights / સ્ત્રોતના હકો: '+meta.source_rights_policy,''].join('\n');
    const content=String(payload).split(/\r?\n/).map((line,i)=>(i>0&&i%14===0?'\n— Prepared with GCO / GCO દ્વારા તૈયાર · '+meta.page+' —\n':'')+line).join('\n');
    return lead+'\n'+content+'\n\n— '+meta.publisher+' · '+meta.page+' —\n';
  }
  function json(payload,meta){return JSON.stringify({gco_attribution:meta,data:payload},null,2)+'\n';}
  function csv(rows,meta){
    const esc=v=>{let s=String(v??'');if(/^[=+@\t\r]/.test(s)||/^-(?!\d)/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
    if(!Array.isArray(rows)||!rows.length)throw Error('CSV rows required');
    const tail=[meta.publisher,meta.version,meta.generated_utc,meta.preferred_citation,meta.source_rights_policy,meta.rights,meta.limitations];
    return '\ufeff'+[rows[0].concat(['GCO publisher / પ્રકાશક','Version / આવૃત્તિ','Generated UTC','Recommended citation / સંદર્ભ','Source rights / સ્ત્રોત હકો','Attribution note / ઉલ્લેખ','Limitations / મર્યાદા']),...rows.slice(1).map(row=>row.concat(tail))].map(row=>row.map(esc).join(',')).join('\r\n')+'\r\n';
  }
  function save(filename,body,mime){
    const u=URL.createObjectURL(new Blob([body],{type:mime+';charset=utf-8'}));
    const a=document.createElement('a');a.href=u;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);
  }
  function hold(asset){location.href='download-rights.html?asset='+encodeURIComponent(String(asset||'data export'));}
  function el(tag,content,cls){const e=document.createElement(tag);if(content)e.textContent=content;if(cls)e.className=cls;return e;}
  function decorate(){
    if(document.getElementById('gco-cite-panel'))return;
    const meta=current(),as=el('aside',null,'gco-cite-panel');as.id='gco-cite-panel';as.setAttribute('aria-label','GCO citation and source rights / GCO સંદર્ભ અને સ્ત્રોત હકો');
    const heading=el('strong','Cite this resource / આ સામગ્રીનો સંદર્ભ આપો');
    const cite=el('p',meta.preferred_citation);cite.id='gco-preferred-citation';
    const note=el('p',meta.rights);
    const link=el('a','Download and source rights / ડાઉનલોડ અને સ્ત્રોત હકો');link.href='download-rights.html';
    as.append(heading,cite,note,link);
    document.body.append(as);
    const chapter=location.pathname.split('/').pop().match(/^chapter-(\d{2})\.html$/);
    if(chapter && Number(chapter[1])>=1 && Number(chapter[1])<=20){
      const nav=el('div',null,'gco-research-nav');nav.setAttribute('aria-label','Bilingual reading guide / દ્વિભાષી વાંચન માર્ગદર્શિકા');
      const en=el('a','Chapter guide in English');en.href='research-guide.html?chapter='+chapter[1]+'&lang=en';
      const gu=el('a','ગુજરાતી સમજૂતી વાંચો');gu.href='research-guide.html?chapter='+chapter[1]+'&lang=gu';
      nav.append(el('strong','Research chapter companion / સંશોધન પ્રકરણની સમજૂતી'),en,gu);
      if(['07','08','11','14'].includes(chapter[1])){
        const warning=el('p','Historical chapter count: 102 versus 101 later screened records; all 101 IDs match, and the only older extra record VCS733 is located in Uttarakhand according to its monitoring report. Neither count is an official Gujarat total. / જૂની 102 અને પછીની 101 સંખ્યામાં 101 ID સમાન છે; જૂનો વધારાનો VCS733 અહેવાલ મુજબ ઉત્તરાખંડમાં છે. એકપણ ગુજરાતનો અધિકૃત કુલ આંકડો નથી.');
        warning.append(' ');const a=el('a','Later Gujarat evidence / પછીના ગુજરાત પુરાવા');a.href='gujarat-projects.html';warning.append(a);nav.append(warning);
      }
      const main=document.querySelector('main');if(main)main.prepend(nav);else {const header=document.querySelector('header');if(header)header.after(nav);else document.body.prepend(nav);}
    }
    const mark=el('div',null,'gco-print-mark');mark.setAttribute('aria-hidden','true');
    for(let i=0;i<3;i++)mark.append(el('span','GCO · GUJARAT CARBON OBSERVATORY'));
    const header=el('div',BRAND,'gco-print-top');
    const footer=el('div',meta.version+' · '+meta.generated_utc.slice(0,10)+' · '+meta.page,'gco-print-bottom');
    document.body.append(mark,header,footer);
  }
  const api={info,text,json,csv,hold,current,saveText:(name,payload)=>save(name,text(payload,current()),'text/plain'),saveJSON:(name,payload)=>save(name,json(payload,current()),'application/json'),saveCSV:(name,rows)=>save(name,csv(rows,current()),'text/csv')};
  if(typeof module==='object'&&module.exports)module.exports={info,text,json,csv};
  if(typeof document!=='undefined'){root.GCOExport=api;if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',decorate,{once:true});else decorate();}
})(typeof window!=='undefined'?window:globalThis);
