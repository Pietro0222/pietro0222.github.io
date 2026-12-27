/* interruttore Legends: globale, ricordato, spento di default */
const NUM={};const numFill=()=>{const lg=LG();VOLS.forEach(v=>{let i=0;(v.parts||[]).forEach((p,pi)=>p.ch.forEach((c,ci)=>{let t='';if(!(c[3]&&!lg)){i++;t=(c[3]?'L':'')+i}NUM[v.id+'|'+pi+'|'+ci]=t;if(c[2])NUM[c[2]]=t}))});document.querySelectorAll('.cn').forEach(e=>{const t=NUM[e.dataset.s||e.dataset.k];if(t)e.textContent=t})};
const setLG=on=>{document.body.classList.toggle('lg',on);$('#lgbtn').setAttribute('aria-pressed',on);try{localStorage.setItem('cronache-legends',on?'1':'0')}catch(e){}drawMaps();numFill()};
let lg0=false;try{lg0=localStorage.getItem('cronache-legends')==='1'}catch(e){}
setLG(lg0);
$('#lgbtn').addEventListener('click',()=>setLG(!LG()));

/* navigazione */
const crumb=h=>{let c='<span>Frontespizio</span>';
 if(CH[h]){const x=CH[h],v=vol(x.v);c=`<span><a href="#volume-${v.id}">${v.lg||v.pro?'':'Vol. '+v.n+' · '}${esc(v.t)}</a></span>${x.p?`<span>Parte ${x.p}</span>`:''}<span>${x.lg?'Legends · ':''}Cap. <data class="cn" data-s="${h}">${x.n}</data> · ${esc(x.t)}</span>`}
 else if(h.startsWith('volume-')){const v=vol(h.slice(7));if(v)c=`<span>${v.pro?'Prologo':v.lg?'Legends':'Vol. '+v.n+' · '+esc(v.t)}</span>`}
 else if(h.startsWith('frammenti-')){const v=vol(h.slice(10));if(v)c=`<span><a href="#volume-${v.id}">Vol. ${v.n} · ${esc(v.t)}</a></span><span>Frammenti dell'era</span>`}
 else if(h==='frammenti')c='<span>Frammenti</span>';else if(h==='antologie')c='<span>Antologie</span>';
 else if(h==='nomi')c='<span>Indice dei nomi</span>';else if(h==='luoghi')c='<span>Indice dei luoghi</span>';
 $('#crumb').innerHTML=c};
const show=()=>{const h=location.hash.slice(1);let id='v-frontespizio';
 if(CH[h])id='v-'+h;
 else if(h.startsWith('volume-')&&vol(h.slice(7))?.parts){renderVol(vol(h.slice(7)));id='v-volume'}
 else if(h.startsWith('frammenti-')&&vol(h.slice(10))?.parts){renderFr(vol(h.slice(10)));id='v-sezione'}
 else if(['frammenti','antologie','nomi','luoghi'].includes(h))id='v-'+h;
 document.querySelectorAll('.view').forEach(v=>v.classList.toggle('on',v.id===id));
 document.querySelectorAll('.toc a').forEach(a=>a.toggleAttribute('aria-current',a.getAttribute('href')==='#'+h));
 crumb(h);numFill();document.body.classList.remove('open');$('#menu').setAttribute('aria-expanded','false');scrollTo(0,0)};
addEventListener('hashchange',show);show();
$('#menu').addEventListener('click',()=>{const o=document.body.classList.toggle('open');$('#menu').setAttribute('aria-expanded',o)});


