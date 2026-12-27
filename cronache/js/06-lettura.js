(()=>{
 /* barra di avanzamento della lettura */
 const pr=document.createElement('div');pr.id='prog';document.body.appendChild(pr);
 const upd=()=>{const v=document.querySelector('.view.on article.chap');if(!v){pr.style.width='0';return}
  const r=v.getBoundingClientRect(),h=r.height-innerHeight;pr.style.width=(h>0?Math.min(1,Math.max(0,-r.top/h))*100:0)+'%';
  pr.style.setProperty('--era',getComputedStyle(v.closest('section')).getPropertyValue('--era'))};
 addEventListener('scroll',upd,{passive:true});addEventListener('hashchange',()=>setTimeout(upd,60));
 /* sommario: aperto solo il volume corrente */
 const toc=()=>{const cur=document.querySelector('.toc a[aria-current]');const vols=document.querySelectorAll('.toc details.vol');
  if(!cur){vols.forEach(d=>d.open=false);return}const mine=cur.closest('details.vol');vols.forEach(d=>{if(d!==mine)d.open=false});if(mine){mine.open=true;cur.scrollIntoView({block:'nearest'})}};
 addEventListener('hashchange',()=>setTimeout(toc,30));setTimeout(toc,120);

 /* riempimento della linea del tempo: ere passate piene, era corrente fino al capitolo */
 document.querySelectorAll('.tline').forEach(t=>{const sg=[...t.querySelectorAll('.tl-s')];const k=sg.findIndex(a=>a.classList.contains('on'));const m=t.querySelector('.tl-m');const p=m?parseFloat(m.style.left)||50:50;
  sg.forEach((a,i)=>{a.style.setProperty('--fp',i<k?1:i===k?(p/100).toFixed(3):0);a.classList.toggle('done',i<k)})});

 /* frasi Legends: spazio prima solo se c'è testo prima, spazio dopo solo se c'è testo dopo */
 document.querySelectorAll('.lgi').forEach(e=>{const fw=n=>{while(n&&n.nodeType!==3)n=n.firstChild;return n},lw=n=>{while(n&&n.nodeType!==3)n=n.lastChild;return n};
  let a=fw(e.firstChild);if(a&&/^\s/.test(a.textContent)){a.textContent=a.textContent.replace(/^\s+/,'');e.before(' ')}
  let z=lw(e.lastChild);if(z&&/\s$/.test(z.textContent)){z.textContent=z.textContent.replace(/\s+$/,'');e.after(' ')}});
 document.querySelectorAll('.lgi').forEach(e=>{const t=(n,d)=>{while(n){if((n.textContent||'').trim())return true;n=n[d]}return false};if(t(e.previousSibling,'previousSibling'))e.classList.add('lb');if(t(e.nextSibling,'nextSibling'))e.classList.add('la')});
 /* pagina di volume: nastro delle parti e linea del tempo verticale con la data di ogni capitolo */
 const DATE={};document.querySelectorAll('section.view').forEach(sec=>{const dd=sec.querySelector('.meta2 dd');if(dd)DATE[sec.id.slice(2)]=dd.textContent.trim()});
 const volFix=()=>{const v=document.getElementById('v-volume');if(!v)return;const ps=v.querySelector('.parts');if(!ps||ps.classList.contains('vt'))return;
  ps.classList.add('vt');const pts=[...ps.querySelectorAll('.pt')];
  pts.forEach((p,i)=>{p.id='vpart-'+(i+1);p.querySelectorAll('li').forEach(li=>{const a=li.querySelector('a');if(!a||li.querySelector('em'))return;const d=DATE[(a.getAttribute('href')||'').slice(1)];if(d){const e=document.createElement('em');e.textContent=d;li.appendChild(e)}})});
  const band=document.createElement('nav');band.className='vband';band.setAttribute('aria-label','Parti del volume');
  band.innerHTML=pts.map((p,i)=>{const n=p.querySelectorAll('li').length||1;const sm=p.querySelector('h2 small');const t=p.querySelector('h2').textContent.replace(sm?sm.textContent:'','');return `<a href="#vpart-${i+1}" style="--w:${Math.max(4,n)}"><b>${sm?sm.textContent:''}</b><span>${t}</span></a>`}).join('');
  band.addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();document.querySelector(a.getAttribute('href')).scrollIntoView({behavior:'smooth',block:'start'})});
  ps.parentNode.insertBefore(band,ps);
  const key=(location.hash.match(/^#volume-(.+)/)||[])[1];const ds=DOSS[key]||[];
  const sec=(v.querySelector('.k')||{}).textContent||'';const rn=key=='prologo'?'P':((sec.match(/Volume\s+([IVX]+)/)||[])[1]||'');
  const R=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'];
  const cnt=p=>{const L=[...p.querySelectorAll('li')];const c=L.filter(l=>!l.classList.contains('lgonly')).length;return c===L.length?`${c} registrazioni`:`<span class="nolg">${c} registrazioni</span><span class="lgonly">${L.length} registrazioni</span>`};
  const dz=document.createElement('section');dz.className='dz';dz.setAttribute('aria-label','Parti del volume');
  dz.innerHTML=`<div class="hd"><span>Archivio Storico Galattico · Sezione ${rn} · ${pts.length} ${pts.length==1?'fascicolo':'fascicoli'}</span><u>Archivio Storico Galattico</u></div><div class="gr">`+pts.map((p,i)=>{const sm=p.querySelector('h2 small');const t=p.querySelector('h2').textContent.replace(sm?sm.textContent:'','').trim();const sp=(p.querySelector('.span')||{}).textContent||'';const d=ds[i]||['',''];
   return `<div class="w"><span class="tab">Fascicolo ${pts.length==1&&key=='prologo'?'unico':R[i]}</span><a href="#vpart-${i+1}" data-p="${i}"><div class="cd"><span>Rif. <b>ASG-${rn}.${String(i+1).padStart(2,'0')}</b></span><span>${cnt(p)}</span></div><div class="t">${t}</div><div class="au" aria-hidden="true">${t}</div><div class="s">${sp}</div><p>${d[0]}${d[1]?` <span class="lgonly">${d[1]}</span>`:''}</p><div class="go"><span>Consulta</span><i>Accesso libero</i></div></a></div>`}).join('')+`</div>`;
  dz.addEventListener('click',e=>{const a=e.target.closest('a[data-p]');if(!a)return;e.preventDefault();const p=pts[+a.dataset.p];const f=[...p.querySelectorAll('li a')].find(x=>x.offsetParent!==null||!x.closest('.lgonly'));const first=[...p.querySelectorAll('li')].find(l=>getComputedStyle(l).display!=='none');const ln=(first||p).querySelector('a');if(ln)location.hash=ln.getAttribute('href')});
  ps.parentNode.insertBefore(dz,ps);};
 const vv=document.getElementById('v-volume');if(vv)new MutationObserver(()=>volFix()).observe(vv,{childList:true});volFix();
 /* note a richiesta sotto i 1024 px */
 const pop=document.createElement('div');pop.id='notepop';pop.setAttribute('role','dialog');pop.setAttribute('aria-live','polite');pop.innerHTML='<div></div><button aria-label="Chiudi la nota">×</button>';document.body.appendChild(pop);
 const close=()=>{pop.classList.remove('on');document.querySelectorAll('.nm.act').forEach(x=>x.classList.remove('act'))};pop.querySelector('button').onclick=close;
 const open=nm=>{const n=document.getElementById(nm.getAttribute('aria-describedby')||'');if(!n)return;pop.firstChild.innerHTML=n.innerHTML;
  pop.style.setProperty('--era',getComputedStyle(nm.closest('section')).getPropertyValue('--era'));
  document.querySelectorAll('.nm.act').forEach(x=>x.classList.remove('act'));nm.classList.add('act');
  if(innerWidth>innerHeight){const r=nm.getBoundingClientRect();const w=320;let x=r.left+scrollX;x=Math.min(x,scrollX+innerWidth-w-16);
   let y=r.bottom+scrollY+8;pop.style.left=x+'px';pop.style.top=y+'px';pop.classList.add('on');
   const ph=pop.offsetHeight;if(r.bottom+ph+16>innerHeight)pop.style.top=(r.top+scrollY-ph-8)+'px'}
  else{pop.style.left='';pop.style.top='';pop.classList.add('on')}};
 document.addEventListener('click',e=>{const nm=e.target.closest('.nm');if(nm){open(nm);e.stopPropagation()}else if(!e.target.closest('#notepop'))close()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key==='Enter'&&e.target.classList&&e.target.classList.contains('nm'))open(e.target)});
 addEventListener('hashchange',close);addEventListener('resize',close);addEventListener('scroll',()=>{if(pop.classList.contains('on')&&!pop.dataset.t){pop.dataset.t=1;setTimeout(()=>{delete pop.dataset.t},400)}},{passive:true});


 /* etichette delle carte senza sovrapposizioni: per ogni luogo si prova a destra, a sinistra, sopra, sotto e in diagonale;
    se non c'è posto il nome si nasconde (resta il punto, con il nome al passaggio del mouse) */
 const declutter=(svg,items)=>{const boxes=[];const pad=1.5;
  const ov=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
  items.forEach(it=>boxes.push([it.x-it.r-1,it.y-it.r-1,it.x+it.r+1,it.y+it.r+1]));
  const opts=[[1,0,'start'],[-1,0,'end'],[0,-1,'middle'],[0,1,'middle'],[1,-1,'start'],[1,1,'start'],[-1,-1,'end'],[-1,1,'end']];
  items.forEach(it=>{const t=it.t;t.style.display='';const bb=t.getBBox();const w=bb.width,h=bb.height,g=it.r+3;
   for(const [dx,dy,an] of opts){const x=it.x+dx*g,y=it.y+(dy===0?h*.32:dy<0?-g-h*.18:g+h*.78);
    const x0=an==='start'?x:an==='end'?x-w:x-w/2;const box=[x0-pad,y-h*.8-pad,x0+w+pad,y+h*.2+pad];
    const mine=[it.x-it.r-1,it.y-it.r-1,it.x+it.r+1,it.y+it.r+1];
    if(!boxes.some(b=>ov(b,box)&&!(b[0]===mine[0]&&b[1]===mine[1]))){t.setAttribute('x',x);t.setAttribute('y',y);t.setAttribute('text-anchor',an);boxes.push(box);return}}
   t.style.display='none'})};
 const fixMap=svg=>{if(!svg||!svg.querySelector('a text'))return;const its=[...svg.querySelectorAll('a')].map(a=>{const c=a.querySelector('circle'),t=a.querySelector('text');if(!c||!t)return null;
   return{x:+c.getAttribute('cx'),y:+c.getAttribute('cy'),r:+(getComputedStyle(c).r||'').replace('px','')||+c.getAttribute('r')||3,t,main:c.getAttribute('fill')!=='#d9f3ff'}}).filter(Boolean);
  its.sort((a,b)=>b.main-a.main);declutter(svg,its)};
 const fixAll=()=>document.querySelectorAll('.view.on .map svg').forEach(fixMap);
 addEventListener('hashchange',()=>{setTimeout(fixAll,350);setTimeout(fixAll,1100)});addEventListener('resize',()=>setTimeout(fixAll,200));setTimeout(fixAll,700);setTimeout(fixAll,1800);
 /* la carta dell'intestazione segue la lettura e mostra i luoghi del paragrafo */
 const railOn=()=>innerWidth>innerHeight;
 const fit=svg=>{const ps=[...svg.querySelectorAll('a')].map(a=>{const id=(a.getAttribute('href')||'').split('#')[1]?.split('/')[0];const c=a.querySelector('circle');return id&&PLC[id]&&c?[PLC[id][1],PLC[id][2],+c.getAttribute('cx'),+c.getAttribute('cy')]:null}).filter(Boolean);
  if(ps.length<2)return null;const a=ps[0],b=ps.find(p=>Math.abs(p[0]-a[0])>5)||ps[1];const k=(b[2]-a[2])/((b[0]-a[0])||1);return{k,ox:a[2]-a[0]*k,oy:a[3]-a[1]*k}};
 const NS='http://www.w3.org/2000/svg';
 const esc2=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
 const NAMES=Object.entries(PLC).filter(([id,v])=>v[0].length>3).map(([id,v])=>[id,new RegExp('(?<!Lord|esercito di|Jedi di)(^|[^\\p{L}])'+esc2(v[0])+'($|[^\\p{L}])','u')]);
 const build=sec=>{const b=sec.querySelector('.body'),sv=sec.querySelector('.cr .map svg');if(!b||!sv||!sv.querySelector('path'))return null;
  /* drawMap (Legends switch, chapter change) empties the svg: the markers must then be built again */
  if(sv._show&&sv._marks.isConnected)return sv;last=null;const T=fit(sv)||{k:.3638,ox:-280.1,oy:-331.4};
  const gd=document.createElementNS(NS,'g'),gp=document.createElementNS(NS,'g');gd.setAttribute('class','rd');gp.setAttribute('class','rp');sv.appendChild(gd);sv.appendChild(gp);sv._marks=gp;
  const fig=sv.closest('.map');let cap=fig.querySelector('.cap2');if(!cap){cap=document.createElement('div');cap.className='cap2';fig.insertBefore(cap,sv.nextSibling)}
  const all=[...new Set([...b.querySelectorAll('.pl')].map(a=>a.dataset.p))].filter(id=>PLC[id]);
  all.forEach(id=>{const c=document.createElementNS(NS,'circle');c.setAttribute('cx',PLC[id][1]*T.k+T.ox);c.setAttribute('cy',PLC[id][2]*T.k+T.oy);c.setAttribute('r',1.5);gd.appendChild(c)});
  sv._show=(ids,prev=[])=>{gp.innerHTML='';const names=[],pn=[],boxes=[];
   const hit=b=>boxes.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]);
   const put=(id,cur)=>{const x=PLC[id][1]*T.k+T.ox,y=PLC[id][2]*T.k+T.oy;
    const c=document.createElementNS(NS,'circle');c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r',cur?3:2.25);if(!cur)c.setAttribute('class','old');
    const w=PLC[id][0].length*(cur?6.9:5.9)+3,right=x<150;const bx=right?[x+6,y-7,x+6+w,y+6]:[x-6-w,y-7,x-6,y+6];
    gp.appendChild(c);if(hit(bx)&&!cur)return;boxes.push(bx);
    const t=document.createElementNS(NS,'text');t.setAttribute('x',right?x+(cur?7:6):x-(cur?7:6));t.setAttribute('y',y+4);t.setAttribute('text-anchor',right?'start':'end');if(!cur)t.setAttribute('class','old');t.textContent=PLC[id][0];gp.appendChild(t)};
   const cur=ids.filter(id=>PLC[id]),old=prev.filter(id=>PLC[id]&&!ids.includes(id));const its=[];
   const mk=(id,isCur)=>{const x=PLC[id][1]*T.k+T.ox,y=PLC[id][2]*T.k+T.oy;const c=document.createElementNS(NS,'circle');c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r',isCur?3:2.25);if(!isCur)c.setAttribute('class','old');gp.appendChild(c);
    const t=document.createElementNS(NS,'text');if(!isCur)t.setAttribute('class','old');t.textContent=PLC[id][0];gp.appendChild(t);its.push({x,y,r:isCur?3:2.25,t})};
   cur.forEach(id=>{mk(id,true);names.push(PLC[id][0])});old.forEach(id=>{mk(id,false);pn.push(PLC[id][0])});
   declutter(sv,its);
   cap.innerHTML=(names.length?'Luoghi del paragrafo<b>'+names.join(', ')+'</b>':'Luoghi del capitolo<b>'+all.map(id=>PLC[id][0]).join(', ')+'</b>')};
  sv._show([]);return sv};
 let last=null;
 const spy=()=>{if(!railOn())return;const sec=document.querySelector('.view.on');if(!sec)return;const ar=sec.querySelector('article.chap');if(!ar)return;
  const sv=build(sec);if(!sv)return;const b=sec.querySelector('.body');
  ar.classList.toggle('reading',b.getBoundingClientRect().top<innerHeight*.35);
  let best=null;for(const p of b.querySelectorAll(':scope > p, .nf p')){if(!p.offsetParent)continue;const q=p.getBoundingClientRect();if(q.bottom>innerHeight*.3&&q.top<innerHeight*.75){best=p;break}}
  const pids=p=>{const t=p.textContent;const s=new Set([...p.querySelectorAll('.pl')].map(a=>a.dataset.p));
   for(const [id,v] of NAMES){if(!s.has(id)&&v.test(t))s.add(id)}return [...s]};
  let ids=best?pids(best):[];
  if(best&&!ids.length){let n=best;while(n&&!ids.length){n=n.previousElementSibling;if(!n||n.tagName==='H2')break;ids=pids(n)}}const key=sec.id+'|'+ids.join();
  const prev=[];if(best){for(const p of b.querySelectorAll(':scope > p, .nf p')){if(p===best)break;if(p.offsetParent)pids(p).forEach(id=>{if(!prev.includes(id))prev.push(id)})}prev.reverse()}
  if(key===last)return;last=key;sec.querySelectorAll('.pl.hot').forEach(a=>a.classList.remove('hot'));if(best)best.querySelectorAll('.pl').forEach(a=>a.classList.add('hot'));sv._show(ids,prev)};
 addEventListener('scroll',()=>requestAnimationFrame(spy),{passive:true});addEventListener('resize',()=>{last=null;spy()});addEventListener('hashchange',()=>{last=null;setTimeout(spy,400);setTimeout(spy,1200)});document.getElementById('lgbtn')?.addEventListener('click',spy);setTimeout(spy,800);setTimeout(spy,2000);
})();
