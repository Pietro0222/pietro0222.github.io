/* indici nomi e luoghi: registro d'archivio */
(function(){
 const ROM=['P','I','II','III','IV','V','VI','VII','VIII','IX'];
 const norm=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
 function build(){
  const vc={};document.querySelectorAll('#toc details.vol').forEach((d,i)=>{const n=(d.querySelector('summary b')||{}).textContent;const c=d.style.getPropertyValue('--c');if(n&&c){const t=n.trim();vc[t]=c.trim()}});
  const ord={};let k=0;document.querySelectorAll('#toc a[href^="#"]').forEach(a=>{const s=a.getAttribute('href').slice(1);if(!(s in ord))ord[s]=k++});
  [['nomi','Registro dei nomi','nomi'],['luoghi','Registro dei luoghi','luoghi']].forEach(([id,tab,w])=>{
   const dl=document.getElementById(id);if(!dl||dl.dataset.rx)return;dl.dataset.rx=1;
   const sec=dl.closest('section');sec.classList.add('rx');
   const h1=sec.querySelector('h1'),d=sec.querySelector('p.d');
   const head=document.createElement('div');head.className='rxh';
   const ents=[...dl.children];
   head.innerHTML='<span class="tab">Archivio Storico Galattico · '+tab+'</span><div class="rxt"></div><div class="rxs"><svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="7" cy="7" r="5"/><path d="M11 11l3.5 3.5"/></svg><input type="search" placeholder="Filtra i '+w+'…" aria-label="Filtra i '+w+'"><span class="rxc"></span></div><nav class="rxa" aria-label="Lettere"></nav>';
   const t=head.querySelector('.rxt');if(h1)t.appendChild(h1);if(d)t.appendChild(d);
   dl.before(head);
   const groups={};const order=[];
   ents.forEach(div=>{
    const dt=div.querySelector('dt'),dd=div.querySelector('dd');if(!dt||!dd)return;
    const nm=dt.textContent.trim();let L=norm(nm).replace(/^[^a-z0-9]+/,'')[0]||'#';if(!/[a-z]/.test(L))L='#';L=L.toUpperCase();
    div.className='rxe';div.dataset.n=norm(nm);
    const nmS=document.createElement('button');nmS.type='button';nmS.className='rxn';nmS.setAttribute('aria-expanded','false');nmS.textContent=nm;dt.textContent='';dt.appendChild(nmS);
    const meta=document.createElement('span');meta.className='rxm';nmS.appendChild(meta);
    const hm=dd.querySelector('a.hmx');if(hm){hm.textContent='HOLOMAP';hm.title='Apri '+nm+' su HOLOMAP';dt.appendChild(hm)}
    nmS.addEventListener('click',()=>{const o=div.classList.toggle('open');nmS.setAttribute('aria-expanded',o)});
    const ix=[...dd.querySelectorAll('.ix')];
    ix.forEach(sp=>{const a=sp.querySelector('a');if(!a)return;const s=a.getAttribute('href').slice(1);sp.dataset.o=(s in ord)?ord[s]:9999;
     const txt=a.textContent;const m=txt.match(/^(Prologo|Vol\.\s*([IVX]+))/);const v=m?(m[2]||'0'):'';
     let ttl=(txt.split(' · ').slice(1).join(' · ')||txt).trim();const lg=/\(Legends\)\s*$/.test(ttl);ttl=ttl.replace(/\s*\(Legends\)\s*$/,'');
     const cn=a.querySelector('data.cn');a.textContent='';a.className='rxr';
     const b=document.createElement('b');b.textContent=v;if(vc[v]){b.style.setProperty('--c',vc[v]);a.style.setProperty('--c',vc[v])}
     const i=document.createElement('i');if(cn)i.appendChild(cn);
     const t2=document.createElement('span');t2.textContent=ttl;
     a.append(b,i,t2);if(lg||sp.classList.contains('lgonly')){const l=document.createElement('em');l.textContent='L';l.title='Legends';a.appendChild(l)}});
    ix.sort((x,y)=>x.dataset.o-y.dataset.o);dd.textContent='';ix.forEach(x=>dd.appendChild(x));
    if(!groups[L]){groups[L]=[];order.push(L)}groups[L].push(div)});
   dl.textContent='';
   order.sort((a,b)=>a==='#'?-1:b==='#'?1:a.localeCompare(b));
   const nav=head.querySelector('.rxa');
   order.forEach(L=>{const g=document.createElement('div');g.className='rxg';g.id=id+'-'+(L==='#'?'0':L.toLowerCase());
    const h=document.createElement('div');h.className='rxl';h.textContent=L;g.appendChild(h);
    const box=document.createElement('div');box.className='rxb';groups[L].forEach(e=>box.appendChild(e));g.appendChild(box);dl.appendChild(g);
    const a=document.createElement('a');a.href='#'+g.id;a.textContent=L;a.addEventListener('click',ev=>{ev.preventDefault();g.scrollIntoView({behavior:'smooth',block:'start'})});nav.appendChild(a)});
   const inp=head.querySelector('input'),cnt=head.querySelector('.rxc');
   const ROMI={'0':0,P:0,I:1,II:2,III:3,IV:4,V:5,VI:6,VII:7,VIII:8,IX:9};
   const meta=()=>{const lg=document.body.classList.contains('lg');dl.querySelectorAll('.rxe').forEach(e=>{const v=[...e.querySelectorAll('dd .ix')].filter(x=>lg||!x.classList.contains('lgonly'));const m=e.querySelector('.rxm');if(!m)return;const vs=[];v.forEach(x=>{const b=x.querySelector('b');if(b&&!vs.some(y=>y.t===b.textContent))vs.push({t:b.textContent,c:b.style.getPropertyValue('--c')})});vs.sort((a,b)=>(ROMI[a.t]??99)-(ROMI[b.t]??99));m.innerHTML=vs.map(x=>'<b style="--c:'+x.c+'">'+x.t+'</b>').join('')+'<i>'+v.length+(v.length===1?' capitolo':' capitoli')+'</i>'})};
   const upd=()=>{const q=norm(inp.value.trim());let n=0;dl.querySelectorAll('.rxg').forEach(g=>{let gv=0;g.querySelectorAll('.rxe').forEach(e=>{const ok=!q||e.dataset.n.includes(q);e.hidden=!ok;if(ok&&e.querySelector('dd .ix:not(.lgonly)')||ok&&document.body.classList.contains('lg')){gv++;n++}});g.hidden=!gv;const a=nav.querySelector('a[href="#'+g.id+'"]');if(a)a.classList.toggle('off',!gv)});cnt.textContent=n.toLocaleString('it-IT')+' voci';meta()};
   inp.addEventListener('input',upd);new MutationObserver(upd).observe(document.body,{attributes:true,attributeFilter:['class']});upd()});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(build,0));else setTimeout(build,0);
})();

