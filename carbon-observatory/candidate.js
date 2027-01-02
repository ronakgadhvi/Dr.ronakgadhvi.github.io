'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const body=document.body, main=document.querySelector('main');
 const current=location.pathname.split('/').pop()||'index.html';
 const nativeSwitch=document.getElementById('lang');
 let preferred=new URLSearchParams(location.search).get('lang')==='gu'?'gu':'en';
 const links=[
 ['index.html','Home','મુખ્ય પૃષ્ઠ'],['open-geoatlas.html','GIS atlas','GIS એટલસ'],['coastal-geoatlas.html','Coastal & CRZ','દરિયાકાંઠો અને CRZ'],['spatial-explorer.html','LGD explorer','LGD નકશા'],['visual-intelligence.html','Visual atlas','દૃશ્ય માહિતી'],['thematic-intelligence.html','Sector intelligence','વિષયવાર માહિતી'],['learn.html','Academy','અકાદમી'],
 ['calculators.html','Calculators','ગણતરીઓ'],['project-roadmap.html','Project roadmap','પ્રોજેક્ટ માર્ગ'],
 ['documentation-toolkit.html','Worksheets','કાર્યપત્રકો'],['research.html','Research','સંશોધન'],['source-clearance.html','Sources','સ્ત્રોતો'],['administrative-integration.html','Administration','વહીવટ'],['data-rights.html','Rights & privacy','હકો અને ગોપનીયતા'],
 ['availability.html','Availability','ઉપલબ્ધતા'],['about.html','About','પરિચય']
 ];
 const b=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n};
 const notice=b('p','gco-preview-note','V8.15 · Free education · Detailed evidence under review / મફત શિક્ષણ · વિગતવાર પુરાવાની તપાસ ચાલુ');
 const navigation=b('nav','gco-site-nav');navigation.setAttribute('aria-label','GCO navigation / GCO વિભાગો');
 const brand=b('a','gco-site-brand');brand.href='index.html';brand.dataset.file='index.html';
 const symbol=b('span','gco-site-mark','GCO');symbol.setAttribute('aria-hidden','true');
 const brandText=b('span');brandText.append(b('strong','','Gujarat Carbon Observatory'),b('small','','ગુજરાત કાર્બન ઓબ્ઝર્વેટરી'));brandText.lastChild.lang='gu';
 brand.append(symbol,brandText);navigation.append(brand);
 const group=b('div','gco-site-links');for(const [f,en,gu] of links){const a=b('a');const enText=b('span','',en);enText.lang='en';const guText=b('span','',gu);guText.lang='gu';a.append(enText,document.createTextNode(' '),guText);a.href=f;a.dataset.file=f;if(f===current)a.setAttribute('aria-current','page');group.append(a)}navigation.append(group);
 const choices=b('div','gco-language-choice');
 if(!nativeSwitch){choices.setAttribute('aria-label','Tool language / સાધનની ભાષા');choices.append(b('span','gco-language-caption','Tool language / સાધનની ભાષા'));
 for(const [code,label] of [['en','English'],['gu','ગુજરાતી']]){const button=b('button','',label);button.type='button';button.dataset.lang=code;button.lang=code;button.title='Choose language for the learning tools / અભ્યાસ સાધનોની ભાષા પસંદ કરો';button.addEventListener('click',()=>{preferred=code;updateNav();});choices.append(button)}navigation.append(choices)}
 // Keep language in links only. No client-side storage, visitor data or query forwarding.
 function updateNav(){
   if(nativeSwitch)preferred=document.documentElement.lang==='gu'?'gu':'en';
   for(const a of navigation.querySelectorAll('a[data-file]')){const target=a.dataset.file+(preferred==='gu'?'?lang=gu':'');if(a.getAttribute('href')!==target)a.href=target}
   for(const button of choices.querySelectorAll('button'))button.setAttribute('aria-pressed',String(button.dataset.lang===preferred));
   for(const a of document.querySelectorAll('a[href^="availability.html"]'))if(!a.closest('.gco-site-nav')&&!a.hasAttribute('data-access-overview'))a.classList.add('gco-held-link');
   for(const a of document.querySelectorAll('[data-gco-module]')){const [dest,fragment]=a.dataset.gcoModule.split('#');const target=dest+(preferred==='gu'?(dest.includes('?')?'&':'?')+'lang=gu':'')+(fragment?'#'+fragment:'');if(a.getAttribute('href')!==target)a.href=target}
 }
 body.prepend(notice,navigation);
 if(main){if(!main.id)main.id='gco-main';main.tabIndex=-1;const skip=b('a','gco-skip','Skip to content / મુખ્ય સામગ્રી પર જાઓ');skip.href='#'+main.id;body.prepend(skip)}
 updateNav();
 new MutationObserver(updateNav).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 new MutationObserver(updateNav).observe(body,{childList:true,subtree:true});
});