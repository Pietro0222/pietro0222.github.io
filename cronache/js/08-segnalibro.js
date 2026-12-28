/* segnalibro: ultimo capitolo letto, solo nella memoria del browser di chi legge; compare nel riquadro del suo volume */
(()=>{const KEY='cronache-ultimo';const get=()=>{try{return localStorage.getItem(KEY)}catch(e){return null}};const put=v=>{try{localStorage.setItem(KEY,v)}catch(e){}};
 const show=()=>{document.querySelectorAll('.vc .resume').forEach(x=>x.remove());const id=get();const sec=id&&document.getElementById('v-'+id);if(!sec||!sec.querySelector('.chap'))return;
  const tl=document.querySelector('#toc a[href="#'+id+'"]');const vol=tl&&tl.closest('details.vol');const va=vol&&vol.querySelector('.sec a[href^="#volume-"]');if(!va)return;
  const card=document.querySelector('.vc[href="'+va.getAttribute('href')+'"]');if(!card)return;
  const k=((sec.querySelector('.k')||{}).textContent||'').replace(/\s+/g,' ');const cap=(k.match(/Capitolo\s+\S+/)||[''])[0];
  const r=document.createElement('span');r.className='resume';r.setAttribute('role','link');r.tabIndex=0;
  r.innerHTML='<i>Riprendi'+(cap?' · '+cap.replace('Capitolo','cap.').replace(/</g,'&lt;'):'')+'</i><b>'+((sec.querySelector('h1')||{}).textContent||'').replace(/</g,'&lt;')+'</b>';
  const go=e=>{e.preventDefault();e.stopPropagation();location.hash='#'+id};r.addEventListener('click',go);r.addEventListener('keydown',e=>{if(e.key==='Enter')go(e)});card.appendChild(r)};
 const track=()=>{const id=location.hash.slice(1);const sec=id&&document.getElementById('v-'+id);if(sec&&sec.querySelector('.chap'))put(id);show()};
 addEventListener('hashchange',track);track();
})();
/* sommario: il punto dopo il numero è disegnato col colore del numero (data:after), qui si toglie quello di testo */
(()=>{const t=document.getElementById('toc');if(!t)return;const fix=()=>t.querySelectorAll('li a data').forEach(d=>{const n=d.nextSibling;if(n&&n.nodeType===3&&/^\.\s/.test(n.textContent))n.textContent=n.textContent.replace(/^\.\s*/,' ')});fix();new MutationObserver(fix).observe(t,{childList:true,subtree:true,characterData:true})})();
/* capitoli solo Legends: interfaccia nel colore dell'era del volume, con i segni Legends in oro */
(()=>{const GOLD=/^#e6b84a$/i;document.querySelectorAll('section.view').forEach(sec=>{const e=(sec.style.getPropertyValue('--era')||'').trim();if(!GOLD.test(e)||!sec.querySelector('.chap'))return;
 const a=document.querySelector('#toc a[href="#'+sec.id.slice(2)+'"]');const vol=a&&a.closest('details.vol');const c=vol&&vol.style.getPropertyValue('--c');if(!c)return;
 sec.style.setProperty('--era',c.trim());sec.classList.add('lgch');const k=sec.querySelector('.chead .k');if(k)[...k.childNodes].forEach(n=>{if(n.nodeType===3&&/Legends/.test(n.textContent)){const sp=document.createElement('span');sp.innerHTML=n.textContent.replace(/Legends/,'<span class="lgw">Legends</span>');n.replaceWith(...sp.childNodes)}})})})();

