const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const vol=id=>VOLS.find(v=>v.id===id);
const written=v=>(v.parts||[]).reduce((a,p)=>a+p.ch.filter(c=>c[2]&&!c[3]).length,0);
const total=v=>(v.parts||[]).reduce((a,p)=>a+p.ch.filter(c=>!c[3]).length,0);

/* sommario laterale */
$('#toc').innerHTML='<h3>Sommario</h3>'+VOLS.map(v=>`<details class="vol${v.parts?'':' wip'}${v.lg?' lgonly':''}" style="--c:${v.c}"${v.parts?' open':''}><summary><b>${v.n}</b><span>${esc(v.t)}</span></summary>`+
 (v.parts?`<div class="sec"><a href="#volume-${v.id}">Introduzione</a></div>`+v.parts.map((p,pi)=>`<details class="part"><summary>${p.n?'Parte '+p.n+' · ':''}${esc(p.t)}</summary><ol>`+p.ch.map((c,ci)=>`<li${c[3]?' class="lgonly"':''}>`+(c[2]?`<a href="#${c[2]}"><data class="cn" data-k="${v.id}|${pi}|${ci}">${c[0]}</data>. ${esc(c[1])}</a>`:`<span><data class="cn" data-k="${v.id}|${pi}|${ci}">${c[0]}</data>. ${esc(c[1])}</span>`)+'</li>').join('')+'</ol></details>').join('')+''
  :'')+'</details>').join('')+
 '<div class="apx"><a href="#frontespizio">Frontespizio</a><a href="#nomi">Indice dei nomi</a><a href="#luoghi">Indice dei luoghi</a></div><div class="avv"><p>Cambusa del Falcon è un progetto amatoriale e senza scopo di lucro, non affiliato né approvato da Lucasfilm Ltd. o The Walt Disney Company. Star Wars e i relativi personaggi, luoghi, marchi e immagini ufficiali appartengono ai rispettivi titolari dei diritti.</p><p>I testi sono scritti con l&#39;aiuto dell&#39;intelligenza artificiale a partire da <a href="https://starwars.fandom.com/" target="_blank" rel="noopener">Wookieepedia</a> e sono rilasciati, come gli originali, con licenza <a href="https://creativecommons.org/licenses/by-sa/3.0/deed.it" target="_blank" rel="noopener">CC BY-SA 3.0</a>; le fonti sono indicate in fondo a ogni capitolo. Le carte sono ricostruzioni amatoriali.</p><p>Segnalazioni o rimozioni: <a href="mailto:starwarsita.redazione@gmail.com">starwarsita.redazione@gmail.com</a></p><p><a class="avv-pr" href="/privacy/">Informativa privacy</a></p></div>';
document.querySelectorAll('.toc .part').forEach(d=>{if(d.querySelector('a'))d.open=true});

/* frontespizio */
const VDESC={prologo:'La nascita della galassia, i mondi della Forza, i primi popoli e i primi viaggi fra le stelle.',vecchia:'La nascita dei Jedi e della Repubblica, le grandi rotte e i millenni di guerre contro i Sith.',alta:"L'età d'oro: la Frontiera, i Jedi pionieri, il Sentiero della Mano Aperta e la guerra contro i Nihil.",caduta:"Il secolo che porta da una Repubblica in crisi alle Guerre dei Cloni e all'Ordine 66.",impero:"L'Impero di Palpatine, la caccia ai Jedi e i primi semi della ribellione.",ribellione:"L'Alleanza Ribelle, la Morte Nera e la guerra fino alla battaglia di Endor.",nuova:"La Nuova Repubblica, i resti dell'Impero e una pace fragile.",ordine:'Il Primo Ordine, la Resistenza e la guerra che riapre il conflitto fra Jedi e Sith.',jedi:'Dopo Exegol: una galassia da ricostruire e un nuovo Ordine Jedi.'};
const VDATE={prologo:'Dalle origini al 25.000 BBY circa',vecchia:'c. 25.000 – 501 BBY'};
$('#vols').innerHTML=VOLS.map(v=>`<a class="vc cut${v.parts?'':' wip'}${v.lg?' lgonly':''}" style="--c:${v.c}" href="#${v.parts?'volume-'+v.id:'frontespizio'}"><span class="n">${v.n}</span><h2>${esc(v.t)}</h2><span class="s">${esc(VDESC[v.id]||'')}</span><span class="st">${esc(VDATE[v.id]||v.a)}</span></a>`).join('');


/* pulsanti di capitolo sopra «Fuori dagli archivi» */
document.querySelectorAll('article.chap .body').forEach(b=>{const p=b.querySelector('.pager'),o=b.querySelector('.oob');if(p&&o)o.parentNode.insertBefore(p,o)});
/* linea del tempo nell'intestazione dei capitoli */
(()=>{const VS=VOLS.filter(v=>!v.lg);const N=VS.length;
 const VSTART={prologo:'origini',vecchia:'25.000',alta:'500',caduta:'100',impero:'19 BBY',ribellione:'0',nuova:'5 ABY',ordine:'34',jedi:'35'};
 const VEND={prologo:'25.000 BBY',vecchia:'501 BBY',alta:'100 BBY',caduta:'19 BBY',impero:'0 BBY',ribellione:'5 ABY',nuova:'34 ABY',ordine:'35 ABY',jedi:'oggi'};
 const VFROM={prologo:'Prima della storia',vecchia:'25.000 BBY',alta:'500 BBY',caduta:'100 BBY',impero:'19 BBY',ribellione:'0 BBY',nuova:'5 ABY',ordine:'34 ABY',jedi:'35 ABY'};
 const EV={prologo:[['via-stelle','27.000 BBY','Nasce l\'iperguida']],
  vecchia:[['primo-tempio','25.025 BBY','Nasce l\'Ordine Jedi'],['mondi-fondatori','25.000 BBY','Fondazione della Repubblica'],['ultimo-sith','1032 BBY','Battaglia di Ruusan: i Sith scompaiono']],
  alta:[['alta-disastro','232 BBY','Grande Disastro iperspaziale'],['alta-caduta-starlight','230 BBY','Caduta del Faro Starlight'],['alta-fine-nihil','228 BBY','Sconfitta dei Nihil']],
  caduta:[['caduta-battaglia-naboo','32 BBY','Battaglia di Naboo: tornano i Sith'],['caduta-geonosis','22 BBY','Inizio delle Guerre dei Cloni'],['ordine-66','19 BBY','Ordine 66 e nascita dell\'Impero']],
  impero:[['impero-ghorman','2 BBY','Massacro di Ghorman'],['impero-atollon','2 BBY','Nasce l\'Alleanza Ribelle'],['impero-scarif','1 BBY','Battaglia di Scarif']],
  ribellione:[['ribellione-yavin','0 BBY','Distruzione della Morte Nera'],['ribellione-hoth','3 ABY','Battaglia di Hoth'],['ribellione-endor','4 ABY','Endor: muore l\'Imperatore'],['ribellione-jakku','5 ABY','Battaglia di Jakku: fine dell\'Impero']],
  nuova:[['nuova-concordato','5 ABY','Concordato galattico'],['nuova-legami','28 ABY','Leia fonda la Resistenza'],['nuova-kylo-ren','28 ABY','Distruzione del tempio di Luke'],['nuova-guerra-fredda','29 ABY','Il Primo Ordine si riarma']],
  ordine:[['ordine-starkiller','34 ABY','Distruzione della Repubblica'],['ordine-crait','34 ABY','Battaglia di Crait'],['ordine-exegol','35 ABY','Battaglia di Exegol: fine dei Sith']],jedi:[]};
 const chs=(v,lg)=>{const a=[];(v.parts||[]).forEach(p=>(p.ch||[]).forEach(c=>{if(c[2]&&(lg||!c[3]))a.push(c)}));return a};
 const SPAN={prologo:[-13000000000,-25000],vecchia:[-25000,-501],alta:[-500,-100],caduta:[-100,-19],impero:[-19,0],ribellione:[0,5],nuova:[5,34],ordine:[34,35],jedi:[35,36]};
 const VLAB={prologo:['13 miliardi BBY','25.000 BBY'],vecchia:['25.000 BBY','501 BBY'],alta:['500 BBY','100 BBY'],caduta:['100 BBY','19 BBY'],impero:['19 BBY','0 BBY'],ribellione:['0 BBY','5 ABY'],nuova:['5 ABY','34 ABY'],ordine:['34 ABY','35 ABY'],jedi:['35 ABY','']};
 const yrs=t=>{t=(t||'').replace(/(\d)\.(\d{3})/g,'$1$2').replace(/(\d+)\s*miliard[io]/g,(m,a)=>String(a*1e9)).replace(/(\d+)\s*milion[ei]/g,(m,a)=>String(a*1e6));const out=[];const re=/(\d+)\s*(BBY|ABY)?/g;let m,pend=[];while((m=re.exec(t))){pend.push(+m[1]);if(m[2]){pend.forEach(n=>out.push(m[2]==='BBY'?-n:n));pend=[]}}
  if(pend.length){const era=/ABY/.test(t)?1:-1;pend.forEach(n=>out.push(era*n))}return out};
 const mid=t=>{const y=yrs(t);return y.length?(Math.min(...y)+Math.max(...y))/2:null};
 const dtxt=(id,lg)=>{const sc=document.getElementById('v-'+id);const d=sc&&sc.querySelector('.meta2 dd');if(!d)return '';const c=d.cloneNode(true);c.querySelectorAll(lg?'.nolg':'.lgonly').forEach(z=>z.remove());return c.textContent.trim()};
 const bar=(v,sl,lg,dd)=>{const a=chs(v,lg);const k=a.findIndex(c=>c[2]===sl);if(k<0)return '';const sp=SPAN[v.id]||[0,1];
  const fy=v.id==='prologo'?(y=>{const a=Math.max(25000,-y);if(a>=1e6)return Math.max(0,Math.min(1/3,(Math.log10(13e9)-Math.log10(a))/(Math.log10(13e9)-6)/3));if(a>=1e5)return 1/3+(6-Math.log10(a))/3;return 2/3+(1e5-a)/(1e5-25000)/3}):(y=>Math.max(0,Math.min(1,(y-sp[0])/(sp[1]-sp[0]))));const X=f=>(12+76*f).toFixed(2);
  const ys=a.map(c=>mid(dtxt(c[2],lg)));
  for(let i=0;i<ys.length;i++)if(ys[i]===null||ys[i]<sp[0]-1||ys[i]>sp[1]+1){let p=i-1;while(p>=0&&ys[p]===null)p--;let q=i+1;while(q<ys.length&&(ys[q]===null))q++;const yp=p>=0?ys[p]:sp[0],yq=q<ys.length?ys[q]:sp[1];ys[i]=ys[i]===null?(yp+yq)/2:Math.max(sp[0],Math.min(sp[1],ys[i]))}
  let fk=fy(ys[k]);const yk=yrs(dtxt(sl,lg));let fa=yk.length?fy(Math.min(...yk)):fk,fb=yk.length?fy(Math.max(...yk)):fk;
  let yr=dtxt(sl,lg);if(v.id==='prologo'&&!yk.length){fa=0;fb=1/3;fk=1/6;yr=''}
  const E=(EV[v.id]||[]).map(e=>({e,f:fy(mid(e[1])),on:e[0]===sl}));
  const build=(W,mw,vis)=>{const ev=E.filter(o=>!o.on).map(o=>({o,f:o.f,px:(.12+.76*o.f)*W,w:Math.max(o.e[1].length*7,Math.min(mw,o.e[2].length*6.4))})).sort((p,q)=>p.f-q.f);
    const cl=[];ev.forEach(z=>{const g=cl[cl.length-1];if(g){const p=g[g.length-1];if(z.px-z.w/2<p.px+p.w/2+10){g.push(z);return}}cl.push([z])});
    if(cl.some(g=>g.length>1)){const WW=vis==='vm'?300:600;let out='',y=16;const fl=cl.flat(),all=[...fl.filter(z=>z.f<=.5).sort((p,q)=>q.f-p.f),...fl.filter(z=>z.f>.5).sort((p,q)=>p.f-q.f)];all.forEach((z,r)=>{const x=+X(z.f),rt=z.f<=.5,sp=(rt?(100-x):x)/100*WW-16,lw=z.o.e[1].length*6+z.o.e[2].length*5.2,ln=Math.max(1,Math.ceil(lw/Math.max(60,sp)));
      out+=`<i class="tl2-k ${vis}" style="left:${x}%;height:${y}px"></i><i class="tl2-h ${vis}" style="left:${rt?x:x-2}%;width:2%;top:${y}px"></i><span class="tl2-e2 ${vis} tw" style="${rt?`left:calc(${x}% + 10px)`:`right:calc(${(100-x).toFixed(2)}% + 10px)`};top:${y}px;max-width:calc(${(rt?100-x:x).toFixed(2)}% - 14px);text-align:${rt?'left':'right'}"><b>${esc(z.o.e[1])}</b> ${esc(z.o.e[2])}</span>`;
      y+=Math.max(20,ln*12+8)});return {out,h:y+6}}
    if(false){const lw=z=>z.e[1].length*6.6+z.e[2].length*6.1+14,ex=g=>{const tl=g[0].f>.42;const m=Math.max(...g.map(z=>lw(z.o)));return tl?[g[0].px-12-m,g[g.length-1].px]:[g[0].px,g[g.length-1].px+12+m]},ed=g=>g.length===1?[g[0].px-g[0].w/2,g[0].px+g[0].w/2]:ex(g);let ch=true;while(ch){ch=false;for(let i=0;i<cl.length-1;i++){const a=ed(cl[i]),b=ed(cl[i+1]);if(a[1]+8>b[0]){cl.splice(i,2,cl[i].concat(cl[i+1]));ch=true;break}}}}
    let h=46,out='';
    cl.forEach(g=>{if(g.length===1){const z=g[0];out+=`<i class="tl2-k ${vis}" style="left:${X(z.f)}%;height:9px"></i><span class="tl2-e1 ${vis}" style="left:${X(z.f)}%"><b>${esc(z.o.e[1])}</b><span class="tl2-et">${esc(z.o.e[2])}</span></span>`;return}
     const toLeft=g[0].f>.42;const rows=toLeft?g:[...g].reverse();const x0=X(g[0].f),x1=X(g[g.length-1].f);
     rows.forEach((z,r)=>{const y=16+r*21,x=X(z.f);
      out+=`<i class="tl2-k ${vis}" style="left:${x}%;height:${y}px"></i>`;
      out+=toLeft?`<i class="tl2-h ${vis}" style="left:calc(${x0}% - 8px);width:calc(${(x-x0).toFixed(2)}% + 8px);top:${y}px"></i><span class="tl2-e2 ${vis} l" style="left:calc(${x0}% - 12px);top:${y}px"><b>${esc(z.o.e[1])}</b> ${esc(z.o.e[2])}</span>`
                 :`<i class="tl2-h ${vis}" style="left:${x}%;width:calc(${(x1-x).toFixed(2)}% + 8px);top:${y}px"></i><span class="tl2-e2 ${vis} r" style="left:calc(${x1}% + 12px);top:${y}px"><b>${esc(z.o.e[1])}</b> ${esc(z.o.e[2])}</span>`});
     h=Math.max(h,16+(g.length-1)*21+16)});
    return {out,h}};
  const M=build(350,96,'vm'),D=build(640,150,'vd');
  const evs=M.out+D.out,tks='';const rm=[0],rd=[0];const mx=()=>1;
  const L=VLAB[v.id]||['',''];const BK=f=>v.id==='prologo'&&fb>fa+.01&&(Math.abs(f-1/3)<.004||Math.abs(f-2/3)<.004);
  return `<div class="tl2-z ${lg?'lgonly':'nolg'}"><div class="tl2-tr"><div class="tl2-ln"><i style="width:${X(fa)}%"></i></div><span class="tl2-end${fa<.01?' hid':''}" style="left:12%">${fk<.12?'':`<em>${esc(L[0])}</em>`}</span><span class="tl2-end${fb>.99?' hid':''}" style="left:88%">${fk>.88?'':`<em>${esc(L[1])}</em>`}</span>${v.id==='prologo'?[[1/3,'1 milione BBY'],[2/3,'100.000 BBY']].map(([f,t])=>`<span class="tl2-brk${f>fa+.004&&f<fb-.004?' on':''}" style="left:${X(f)}%"><b></b>${Math.abs(fk-f)<.08?'':`<em>${t}</em>`}</span>`).join(''):''}<span class="tl2-m" style="left:calc(${X(fa)}% + ${BK(fa)?8:0}px);width:calc(${(X(fb)-X(fa)).toFixed(2)}% + ${8-(BK(fa)?8:0)-(BK(fb)?8:0)}px)"></span>${yr?`<span class="tl2-yr${fk<.22?' al':fk>.78?' ar':''}" style="left:${X(fk)}%">${esc(yr)}</span>`:''}</div><div class="tl2-evs2" style="--hm:${M.h}px;--hd:${D.h}px">${evs}</div></div>`};
 document.querySelectorAll('article.chap .chead .cl').forEach(cl=>{const sec=cl.closest('section');if(!sec)return;const sl=sec.id.replace(/^v-/,'');const ch=CH[sl];if(!ch)return;
  const ci=VS.findIndex(v=>v.id===ch.v);if(ci<0)return;const cur=VS[ci];
  const segs=VS.map((v,i)=>`<span class="tl2-s${i===ci?' on':''}" style="--c:${v.c}" title="${esc((v.pro?'Prologo':'Volume '+v.n)+' · '+v.t+' · '+(VDATE[v.id]||v.a))}"><b>${v.pro?'0':v.n}</b><i></i></span>`).join('');
  const g=.6,x1=(ci/N*100+g).toFixed(2),x2=((ci+1)/N*100-g).toFixed(2);
  const nav=document.createElement('div');nav.className='tline tl2';nav.style.setProperty('--c',cur.c);nav.setAttribute('aria-label','Posizione nella storia');
  nav.innerHTML=`<div class="tl2-ax">${segs}</div><div class="tl2-cone" style="--i:${ci}" aria-hidden="true"></div>${bar(cur,sl,false,sec.querySelector('.meta2 dd'))}${bar(cur,sl,true,sec.querySelector('.meta2 dd'))}`;
  cl.appendChild(nav)});
 /* date centrate sul periodo: si spostano solo quel tanto che serve per non uscire dalla linea */
 const fitYr=()=>document.querySelectorAll('.tl2-yr').forEach(e=>{e.classList.remove('al','ar');e.style.setProperty('--dx','0px');const box=e.closest('.tl2');if(!box||!e.offsetWidth)return;const B=box.getBoundingClientRect(),R=e.getBoundingClientRect();let dx=0;if(R.left<B.left+2)dx=B.left+2-R.left;else if(R.right>B.right-2)dx=B.right-2-R.right;e.style.setProperty('--dx',dx.toFixed(1)+'px')});
 fitYr();addEventListener('resize',fitYr);addEventListener('hashchange',()=>{setTimeout(fitYr,80);setTimeout(fitYr,700)});addEventListener('scroll',()=>{clearTimeout(fitYr.t);fitYr.t=setTimeout(fitYr,120)},{passive:true});document.addEventListener('click',()=>setTimeout(fitYr,60));setTimeout(fitYr,400)})();

/* pagina di volume */
const renderVol=v=>{
 $('#v-volume').style.setProperty('--era',v.c);
 $('#v-volume').innerHTML=`<div class="volhead"><div class="k">${v.pro?'Prologo':v.lg?'Legends':'Volume '+v.n} · ${esc(v.a)}</div><h1>${esc(v.t)}</h1><div class="aur">${esc(v.t)}</div></div>`+
 (INTRO[v.id]||[]).map(t=>typeof t==='string'?`<p class="lead">${esc(t)}</p>`:`<p class="lead nolg">${esc(t.c)}</p><p class="lead lgonly">${esc(t.l)}</p>`).join('')+
 '<div class="parts">'+v.parts.map((p,pi)=>`<section class="pt cut"><h2><small>${p.n?'Parte '+p.n:(v.pro?'Prologo':'Legends')}</small>${esc(p.t)}</h2><div class="span">${esc(p.a)}</div><ol>`+p.ch.map((c,ci)=>`<li${c[3]?' class="lgonly"':''}><i class="cn" data-k="${v.id}|${pi}|${ci}">${c[0]}</i>${c[2]?`<a href="#${c[2]}">${esc(c[1])}</a>${c[3]?'<em>Legends</em>':''}`:`<span class="dr">${esc(c[1])}</span>${c[3]?'<em>Legends</em>':''}`}</li>`).join('')+'</ol></section>').join('')+
 (v.lg||v.pro?'</div>':`</div>`)};
const renderFr=(v)=>{
 $('#v-sezione').innerHTML=v?`<div class="volhead" style="--era:${v.c}"><div class="k">Volume ${v.n} · in fondo al volume</div><h1>Frammenti dell'era</h1></div><p class="lead">Racconti di quest'era che gli archivi non sanno collocare in un momento preciso.</p><div class="empty">Nessun frammento ancora raccolto.</div>`:'' };

