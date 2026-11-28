(()=>{
'use strict';
const toggle=document.querySelector('.menu-toggle'), nav=document.querySelector('#main-nav');
if(toggle&&nav){
 const close=()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');};
 toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});
 document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&nav.classList.contains('open')){close();toggle.focus();}});
 nav.addEventListener('click',ev=>{if(ev.target.closest('a'))close();});
}
for(const img of document.querySelectorAll('.profile-photo img')){
 const hide=()=>{img.hidden=true;};img.addEventListener('error',hide);if(img.complete&&!img.naturalWidth)hide();
}
const search=document.querySelector('#search'), cat=document.querySelector('#category'), year=document.querySelector('#year'), kind=document.querySelector('#kind'), scope=document.querySelector('#scope'), verification=document.querySelector('#verification'),indexFilter=document.querySelector('#index-filter'),coverageFilter=document.querySelector('#coverage-filter');
if(search&&cat&&year&&kind&&scope&&verification&&indexFilter&&coverageFilter){
 const rows=[...document.querySelectorAll('[data-group] [data-paper]')], groups=[...document.querySelectorAll('[data-group]')], count=document.querySelector('#result-count'), empty=document.querySelector('#no-results');
 const norm=x=>x.normalize('NFKC').toLocaleLowerCase();
 function apply(){const terms=norm(search.value.trim()).split(/\s+/).filter(Boolean);let visible=0;
 for(const row of rows){const show=(!cat.value||row.dataset.category===cat.value)&&(!kind.value||row.dataset.type===kind.value)&&(!year.value||row.dataset.year===year.value)&&(!scope.value||(row.dataset.type==='Conference'&&row.dataset.scope.startsWith(scope.value)))&&(!verification.value||row.dataset.verified===verification.value)&&(!indexFilter.value||row.dataset.indexes.split('|').includes(indexFilter.value))&&(!coverageFilter.value||row.dataset.coverage===coverageFilter.value)&&terms.every(t=>norm(row.dataset.search).includes(t));row.hidden=!show;if(show)visible++;}
 for(const group of groups){const n=[...group.querySelectorAll('[data-paper]')].filter(x=>!x.hidden).length;group.hidden=n===0;group.querySelector('.group-count').textContent=n;}
 count.textContent=`${visible} of ${rows.length} records`;empty.hidden=visible!==0;}
 search.addEventListener('input',apply);for(const el of [cat,year,kind,scope,verification,indexFilter,coverageFilter])el.addEventListener('change',apply);
 document.querySelector('#reset').addEventListener('click',()=>{search.value='';cat.value='';year.value='';kind.value='';scope.value='';verification.value='';indexFilter.value='';coverageFilter.value='';apply();search.focus();});apply();
 const status=document.querySelector('#copy-status');
 function showManual(value){
  const d=document.createElement('dialog');d.className='bib-dialog';d.setAttribute('aria-label','BibTeX citation');
  const heading=document.createElement('h2');heading.textContent='BibTeX citation';const p=document.createElement('p');p.textContent='Copy the selected citation manually. Verify the record against the publisher.';
  const area=document.createElement('textarea');area.setAttribute('aria-label','BibTeX citation text');area.readOnly=true;area.value=value;
  const close=document.createElement('button');close.type='button';close.className='btn outline';close.textContent='Close';close.addEventListener('click',()=>d.close());
  d.append(heading,p,area,close);document.body.append(d);d.addEventListener('close',()=>d.remove());d.showModal();area.focus();area.select();
 }
 document.addEventListener('click',async ev=>{const button=ev.target.closest('.copy-bib');if(!button)return;const value=button.dataset.bibtex;let ok=false;
 try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(value);ok=true;}}catch(err){}
 if(!ok){const area=document.createElement('textarea');area.value=value;area.style.position='fixed';area.style.opacity='0';document.body.append(area);area.select();try{ok=document.execCommand('copy');}catch(err){}area.remove();}
 if(ok){button.textContent='Copied';status.textContent='BibTeX copied to clipboard.';setTimeout(()=>{button.textContent='Copy BibTeX';},1800);}else{showManual(value);status.textContent='BibTeX ready for manual copying.';}
 });
}
})();
