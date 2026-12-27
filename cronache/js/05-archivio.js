/*ARCH>*//* ARCHIVIO GALATTICO: accesso, schede di catalogo, schede delle note, ricerca da terminale, carte animate */
(()=>{
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ROM=['','I','II','III','IV','V','VI','VII','VIII','IX','X'];

/* decodifica: le lettere passano dall'Aurebesh all'alfabeto comune, in ordine sparso */
const decode=(el,dur)=>new Promise(res=>{if(RM||!el){res();return}
 const keep=el.innerHTML,txt=el.textContent;el.setAttribute('aria-label',txt);
 el.innerHTML=[...txt].map(c=>c===' '?' ':`<span class="dcd">${esc(c)}</span>`).join('');
 const sp=[...el.querySelectorAll('.dcd')];const t0=performance.now();const at=sp.map(()=>Math.random()*dur*.85);
 const tick=t=>{const e=t-t0;sp.forEach((s,i)=>{if(e>=at[i])s.classList.add('on')});
  if(e<dur)requestAnimationFrame(tick);else{el.innerHTML=keep;el.removeAttribute('aria-label');res()}};
 requestAnimationFrame(tick)});

/* 1. accesso all'archivio: la schermata è già nella pagina (statica, in cima al body); qui si chiude quando tutto è pronto */
const accPronto=()=>{const o=document.getElementById('acc');try{performance.mark('cronache-pronto')}catch(e){}if(!o){document.body.classList.remove('acc-on');return}
 let done=false;const end=()=>{if(done)return;done=true;o.classList.add('out');document.body.classList.remove('acc-on');setTimeout(()=>o.remove(),600)};
 if(o.classList.contains('breve')){setTimeout(end,150);return}
 o.classList.add('pronto');o.addEventListener('click',end);addEventListener('keydown',end,{once:true});setTimeout(end,2600)};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>requestAnimationFrame(accPronto));else requestAnimationFrame(accPronto);

/* 2. schede di catalogo in testa a ogni capitolo */
const lgIn=b=>!!b.querySelector('.lgonly,.lgp,.lgi,.lgb');
document.querySelectorAll('section.view[id^="v-"]').forEach(sec=>{const h=sec.id.slice(2),x=CH[h];if(!x)return;
 const cl=sec.querySelector('.chead .cl'),k=cl&&cl.querySelector('.k');if(!k)return;
 const v=VOLS.find(z=>z.id===x.v)||{};const vr=v.pro?'0':(ROM[v.n]||v.n||'');const b=sec.querySelector('.body');
 const ref=`ASG-${vr}${x.p?'.'+x.p:''}.<data class="cn" data-s="${h}"></data>`;
 let f;
 if(x.lg)f='<span class="apo">Fonti apocrife</span>';
 else if(b&&lgIn(b))f='<span class="nolg">Fonti verificate</span><span class="lgonly">Fonti verificate e apocrife</span>';
 else f='<span>Fonti verificate</span>';
 const d=document.createElement('div');d.className='cat';
 d.innerHTML=`<span>Rif. ${ref}</span>${f}<span class="st">Copia di consultazione</span>`;
 k.insertAdjacentElement('afterend',d)});

/* 3. note come schede d'archivio: dove il nome ricorre nel libro (calcolato alla prima apertura) */
const ORD=[];VOLS.forEach(v=>(v.parts||[]).forEach(p=>p.ch.forEach(c=>{if(c[2]&&CH[c[2]]&&!ORD.includes(c[2]))ORD.push(c[2])})));
let TX=null;const texts=()=>{if(TX)return TX;TX={};ORD.forEach(ch=>{const b=document.querySelector(`.body[data-ch="${CSS.escape(ch)}"]`);if(!b)return;let can='',lg='';
 const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let x;while(x=w.nextNode()){const p=x.parentElement;if(!p||p.closest('aside,.note,.oob,.src,.lgsrc,.pager,.cidx,.box,.meta2,.map'))continue;if(CH[ch].lg||p.closest('.lgonly,.lgb,.lgp,.lgi'))lg+=' '+x.textContent;else can+=' '+x.textContent}
 TX[ch]=[can,lg]});return TX};
const tit=ch=>{const h=document.querySelector(`#v-${CSS.escape(ch)} .chead h1`);return esc(h?h.textContent.trim():CH[ch].t)};
const card=a=>{if(a.dataset.arc||a.classList.contains('gl'))return;a.dataset.arc=1;const nm=a.querySelector('b');if(!nm)return;const name=nm.textContent.trim();if(name.length<3)return;
 const T=texts(),can=[],all=[];ORD.forEach(ch=>{const t=T[ch];if(!t)return;const c=t[0].includes(name);if(c)can.push(ch);if(c||t[1].includes(name))all.push(ch)});
 const foot=(arr,cls)=>{if(!arr.length)return '';const f=arr[0],u=arr[arr.length-1];
  return `<span class="nft ${cls}">${arr.length==1?'Compare in un solo fascicolo':'Ricorre in '+arr.length+' fascicoli'} · prima menzione: <a href="#${f}">cap. <data class="cn" data-s="${f}"></data>, ${tit(f)}</a>${arr.length>1?` · ultima: <a href="#${u}">cap. <data class="cn" data-s="${u}"></data>, ${tit(u)}</a>`:''}</span>`};
 a.insertAdjacentHTML('beforeend',foot(can,'nolg')+foot(all,'lgonly'));numFill()};
const cardFor=nm=>{const n=document.getElementById(nm.getAttribute('aria-describedby')||'');if(n)card(n)};
document.addEventListener('click',e=>{const nm=e.target.closest&&e.target.closest('.nm');if(nm)cardFor(nm)},true);
document.addEventListener('pointerover',e=>{const nm=e.target.closest&&e.target.closest('.nm');if(nm)cardFor(nm)},true);
document.addEventListener('focusin',e=>{if(e.target.classList&&e.target.classList.contains('nm'))cardFor(e.target)},true);
numFill();

/* 4. ricerca come terminale di consultazione: risultati in cascata */
const sxr=()=>{const r=document.getElementById('sxr');if(!r)return false;
 if(!r.querySelector('.thd'))r.insertAdjacentHTML('afterbegin','<div class="thd"><span>Terminale di consultazione</span><span>Archivio Galattico</span></div>');
 const res=r.querySelector('.res');if(res&&!RM)new MutationObserver(()=>{[...res.children].forEach((c,i)=>{c.style.setProperty('--i',Math.min(i,14));c.classList.add('casc')})}).observe(res,{childList:true});return true};
if(!sxr()){const mo=new MutationObserver(()=>{if(sxr())mo.disconnect()});mo.observe(document.body,{childList:true})}

/* 5. carte: dissolvenza dal capitolo precedente e rotte che si disegnano (animazioni Web Animations: non lasciano residui) */
let prev=CH[location.hash.slice(1)]?location.hash.slice(1):null;
const anim=(h,from)=>{if(RM)return;const sv=document.querySelector(`#v-${CSS.escape(h)} svg[data-map]`);if(sv&&sv.dataset.st){delete sv.dataset.st;drawMap(sv);window.__cf&&window.__cf(sv)}if(!sv||!sv.innerHTML)return;
 sv.getAnimations({subtree:true}).forEach(a=>a.cancel());sv.querySelectorAll('g.xf').forEach(g=>g.remove());sv.querySelectorAll(':scope > g.nw').forEach(nw=>{while(nw.firstChild)sv.insertBefore(nw.firstChild,nw);nw.remove()});
 if(from&&from!==h){const ps=document.querySelector(`#v-${CSS.escape(from)} svg[data-map]`);
  if(ps&&ps.innerHTML){const g=document.createElementNS('http://www.w3.org/2000/svg','g');g.setAttribute('class','xf');g.innerHTML=ps.innerHTML.replace(/\bid="([^"]+)"/g,'id="$1-xf"').replace(/url\(#([^)]+)\)/g,'url(#$1-xf)');g.querySelectorAll('g.xf').forEach(x=>x.remove());g.querySelectorAll('g.nw').forEach(nw=>{while(nw.firstChild)nw.parentNode.insertBefore(nw.firstChild,nw);nw.remove()});
   const nw=document.createElementNS('http://www.w3.org/2000/svg','g');nw.setAttribute('class','nw');while(sv.firstChild)nw.appendChild(sv.firstChild);sv.appendChild(g);sv.appendChild(nw);
   const D={duration:900,easing:'ease-in-out'};const a=g.animate([{opacity:1},{opacity:0}],D);nw.animate([{opacity:0},{opacity:1}],D);
   a.onfinish=a.oncancel=()=>{g.remove();if(nw.parentNode===sv){while(nw.firstChild)sv.insertBefore(nw.firstChild,nw);nw.remove()}}}}
 [...sv.querySelectorAll('path[fill="none"][stroke-width="2.2"]')].filter(p=>!p.closest('g.xf')).forEach((p,i)=>{let n=0;try{n=p.getTotalLength()}catch(e){}if(!n)return;
  p.animate([{strokeDasharray:n+' '+n,strokeDashoffset:n},{strokeDasharray:n+' '+n,strokeDashoffset:0}],{duration:1300,delay:300+i*110,easing:'cubic-bezier(.4,0,.2,1)',fill:'backwards'})})};

/* 6. titolo del capitolo che si decodifica all'apertura */
const open=h=>{const t=document.querySelector(`#v-${CSS.escape(h)} .chead h1`);if(t&&!document.body.classList.contains('acc-on'))decode(t,650)};
addEventListener('hashchange',()=>{const h=location.hash.slice(1);if(!CH[h]){prev=null;return}
 const from=prev;prev=h;setTimeout(()=>{anim(h,from);open(h)},30)});
if(prev)setTimeout(()=>anim(prev,null),400);
})();
/* telefono: ritorno alla Cambusa dentro il menu laterale */
(()=>{const toc=document.getElementById('toc');if(!toc)return;
 const add=()=>{if(toc.querySelector('.tochome'))return;const a=document.createElement('a');a.className='tochome';a.href='https://cambusadelfalcon.it/';a.target='_blank';a.rel='noopener';a.textContent='← La Cambusa del Falcon';toc.insertBefore(a,toc.firstChild)};
 add();new MutationObserver(add).observe(toc,{childList:true})})();
/*<ARCH*/
