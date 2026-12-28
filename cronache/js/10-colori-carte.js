/* mappe: aree più piene e sature, bordo colorato tenue con filo scuro al centro (richiesta di Pietro, 13 dicembre) */
(function(){
 const SAT=(h,k)=>{if(!/^#[0-9a-f]{6}$/i.test(h))return h;let r=parseInt(h.slice(1,3),16)/255,g=parseInt(h.slice(3,5),16)/255,b=parseInt(h.slice(5,7),16)/255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b);let H=0,S=0,L=(mx+mn)/2;const d=mx-mn;if(d){S=L>.5?d/(2-mx-mn):d/(mx+mn);H=mx===r?((g-b)/d+(g<b?6:0)):mx===g?(b-r)/d+2:(r-g)/d+4;H/=6}S=Math.min(1,S*k);const f=(p,q,t)=>{t<0&&(t+=1);t>1&&(t-=1);return t<1/6?p+(q-p)*6*t:t<1/2?q:t<2/3?p+(q-p)*(2/3-t)*6:p};const q=L<.5?L*(1+S):L+S-L*S,p=2*L-q;const c=x=>Math.round(x*255).toString(16).padStart(2,'0');return '#'+c(f(p,q,H+1/3))+c(f(p,q,H))+c(f(p,q,H-1/3))};
 const K=1.5;
 function proc(svg){if(svg.dataset.cf)return;const A=[...svg.querySelectorAll('path[fill-rule="evenodd"]')];if(!A.length)return;svg.dataset.cf=1;
  svg.querySelectorAll('pattern rect').forEach(r=>{const f=r.getAttribute('fill');if(f)r.setAttribute('fill',SAT(f,K))});
  let last=A[A.length-1];const L=[];
  A.forEach(p=>{const c=document.createElementNS('http://www.w3.org/2000/svg','path');c.setAttribute('d',p.getAttribute('d'));c.setAttribute('fill','none');c.setAttribute('stroke','#020a12');c.setAttribute('stroke-opacity','.95');c.setAttribute('stroke-width','1.1');c.setAttribute('stroke-linejoin','round');c.setAttribute('pointer-events','none');L.push(c);
   p.setAttribute('stroke-width','2.6');p.setAttribute('stroke-opacity','.55');p.setAttribute('fill-opacity','.3');const f=p.getAttribute('fill');if(f&&f[0]==='#')p.setAttribute('fill',SAT(f,K))});
  L.forEach(c=>{last.after(c);last=c})}
 function leg(){document.querySelectorAll('.map li>i[style]').forEach(i=>{if(i.dataset.cf)return;i.dataset.cf=1;i.setAttribute('style',i.getAttribute('style').replace(/#[0-9a-f]{6}/gi,m=>SAT(m,K)))})}
 const run=()=>{document.querySelectorAll('svg').forEach(s=>{try{proc(s)}catch(e){}});leg()};window.__cf=v=>{if(v.querySelector('path[stroke="#020a12"]'))return;delete v.dataset.cf;try{proc(v)}catch(e){}leg()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(run,60));else setTimeout(run,60);
})();

/* spazi attorno alle frasi Legends: margine solo dove manca davvero uno spazio nel testo visibile (le parti .nolg sono nascoste con Legends acceso) */
(function(){
 const run=()=>{document.querySelectorAll('.lgi').forEach(e=>{
  e.classList.remove('lb','la');
  const vis=(n,d)=>{let s='';while(n){if(!(n.nodeType===1&&n.classList.contains('nolg'))){s=n.textContent||'';if(s.length)return s}n=n[d]}return null};
  const p=vis(e.previousSibling,'previousSibling'),q=vis(e.nextSibling,'nextSibling');
  if(p!==null&&p.trim()&&!/\s$/.test(p))e.classList.add('lb');
  if(q!==null&&q.trim()&&!/^[\s.,;:!?»)\]]/.test(q))e.classList.add('la');
 })};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(run,80));else setTimeout(run,80);
})();
