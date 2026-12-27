/* link di luoghi e date */
document.querySelectorAll('a.yr').forEach(a=>a.href=a.getAttribute('href').replace('TL',TL));
document.querySelectorAll('a.pl').forEach(a=>{const p=PL[a.dataset.p];a.href=HM+(p&&p[4]||a.dataset.p)+(p?'/'+p[3]:'');a.target='_blank';a.rel='noopener';a.title='Apri su HOLOMAP'});
document.querySelectorAll('[data-watch]').forEach(u=>u.innerHTML=(WATCH[u.dataset.watch]||[]).map(w=>w[0]?`<li><a href="${TL}#opera-${w[0]}" target="_blank" rel="noopener">${esc(w[1])}</a></li>`:`<li>${esc(w[1])}${w[2]?' <span class="wnote">· '+esc(w[2])+'</span>':''}</li>`).join(''));

/* indice del capitolo */
document.querySelectorAll('.view .chap').forEach(c=>{const ol=c.querySelector('.cidx ol');if(!ol)return;
 const hs=[...c.querySelectorAll('.body h2')];
 ol.innerHTML=hs.map((h,i)=>`<li><a href="#" data-i="${i}"><i>${i+1}</i>${esc(h.textContent)}</a></li>`).join('');
 ol.addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();hs[+a.dataset.i].scrollIntoView({behavior:'smooth',block:'start'})})});

const GLOSS={"g-bby": ["BBY", "Prima della Battaglia di Yavin: l'anno da cui questi archivi contano il tempo."], "g-iperspazio": ["Iperspazio", "Dimensione che permette di viaggiare più veloci della luce. Le navi la attraversano lungo rotte calcolate."], "g-forza": ["Forza", "Campo di energia creato da tutti gli esseri viventi, che lega insieme la galassia."], "g-jedi": ["Jedi", "Ordine di custodi della pace che usano il lato chiaro della Forza. La sua storia comincia nel Volume I."], "g-sith": ["Sith", "Nemici dei Jedi, seguaci del lato oscuro della Forza. Il loro ordine nasce nel Volume I."], "g-nucleo-profondo": ["Nucleo Profondo", "Il centro della galassia, fitto di stelle antiche, dove viaggiare è difficile e pericoloso."], "g-spazio-selvaggio": ["Spazio Selvaggio", "La fascia quasi inesplorata oltre l'Orlo Esterno."], "g-regioni-ignote": ["Regioni Ignote", "La parte della galassia oltre lo Spazio Selvaggio: le sue rotte iperspaziali sono così instabili che nessuno l'ha mai cartografata per intero."], "g-midichlorian": ["Midi-chlorian", "Organismi microscopici che vivono nelle cellule di ogni essere e lo collegano alla Forza."], "g-kyber": ["Kyber", "Cristalli viventi sensibili alla Forza, capaci di concentrarne l'energia."], "g-repubblica": ["Repubblica Galattica", "L'unione democratica dei mondi della galassia, governata da Coruscant."], "g-senato": ["Senato", "L'assemblea dei rappresentanti dei mondi della Repubblica."], "g-cancelliere": ["Cancelliere Supremo", "Il capo del governo della Repubblica, eletto dal Senato."], "g-spada-laser": ["Spada laser", "L'arma dei Jedi e dei Sith: una lama di energia generata da un cristallo kyber."], "g-olocron": ["Olocron", "Congegno sensibile alla Forza in cui Jedi e Sith conservavano il loro sapere."], "g-mandaloriani": ["Mandaloriani", "Popolo di guerrieri del pianeta Mandalore, a lungo nemici dei Jedi."], "g-hutt": ["Hutt", "Grandi esseri simili a lumache, padroni di un impero criminale nell'Orlo Esterno."], "g-beskar": ["Beskar", "Il ferro mandaloriano, quasi indistruttibile, capace di resistere alle spade laser."], "g-lato-oscuro": ["Lato oscuro", "L'aspetto della Forza legato a rabbia, paura e desiderio di potere, seguito dai Sith."], "g-padawan": ["Padawan", "Un giovane Jedi in addestramento, affidato a un Maestro."], "g-consiglio": ["Consiglio Jedi", "L'organo dei Maestri più anziani che guida l'Ordine Jedi."], "g-signore-oscuro": ["Signore Oscuro dei Sith", "Il titolo del capo dei Sith."], "g-orlo-esterno": ["Orlo Esterno", "La fascia più lontana dal centro della galassia, povera e poco controllata dalla Repubblica."], "g-mondi-nucleo": ["Mondi del Nucleo", "I pianeti più antichi e ricchi della galassia, intorno a Coruscant."], "g-iperguida": ["Iperguida", "Il motore che permette a una nave di entrare nell'iperspazio."], "g-vergenza": ["Vergenza", "Un luogo in cui la Forza si concentra con particolare intensità."], "g-alta-repubblica": ["Alta Repubblica", "L'età d'oro della Repubblica e dei Jedi, che comincia intorno al 500 BBY ed è raccontata nel Volume II."], "g-guerre-cloni": ["Guerre dei Cloni", "La guerra che, circa vent'anni prima della battaglia di Yavin, oppose la Repubblica ai Separatisti; gli storici la usano spesso come punto di riferimento."]};
/* note a margine: alla prima comparsa di ogni nome, per capitolo */
document.querySelectorAll('.body[data-ch]').forEach(b=>{
 const N=Object.assign({},GLOSS,NOTE[b.dataset.ch]||{}),seen=new Set();
 b.querySelectorAll('.nm').forEach(s=>{
  const k=s.dataset.n;if(seen.has(k)||!N[k]||!N[k][1])return;seen.add(k);
  const p=s.closest('p');const n=document.createElement('aside');n.className='note';n.id='n-'+b.dataset.ch+'-'+k;
  n.innerHTML=`<b>${esc(N[k][0])}</b>${esc(N[k][1])}`;if(s.closest('.lgonly'))n.classList.add('lgonly');if(k.startsWith('g-'))n.classList.add('gl');const box=s.closest('.nfb');if(box)box.appendChild(n);else{let r=p;while(r.nextElementSibling&&r.nextElementSibling.classList.contains('note'))r=r.nextElementSibling;r.after(n)}
  s.tabIndex=0;s.setAttribute('aria-describedby',n.id)});
 b.querySelectorAll('.nm').forEach(s=>{const n=document.getElementById('n-'+b.dataset.ch+'-'+s.dataset.n);if(!n)return;
  const on=v=>n.classList.toggle('hl',v);
  s.addEventListener('mouseenter',()=>on(true));s.addEventListener('mouseleave',()=>on(false));
  s.addEventListener('focus',()=>on(true));s.addEventListener('blur',()=>on(false))})});

/* indici: nomi e luoghi arrivano da js/dati/indici.js, calcolati da scripts/aggiorna_cronache.mjs */
const chl=(ch,l)=>{const c=CH[ch],v=vol(c.v);return `<span class="ix${c.lg||l?' lgonly':''}"><a href="#${ch}">${v.pro?'Prologo':'Vol. '+v.n}, cap. <data class="cn" data-s="${ch}">${c.n}</data> · ${esc(c.t)}${c.lg||l?' (Legends)':''}</a></span>`};
const ixd=(name,list,tail='')=>`<div${list.every(x=>CH[x[0]].lg||x[1])?' class="lgonly"':''}><dt>${esc(name)}</dt><dd>${list.map(x=>chl(x[0],x[1])).join('')}${tail}</dd></div>`;


$('#nomi').innerHTML=Object.keys(nomi).sort((a,b)=>a.localeCompare(b,'it')).map(k=>ixd(k,nomi[k])).join('');

/* indice dei luoghi: anche i capitoli in cui il luogo è nominato senza collegamento; Legends riconosciuto da tutte le marcature */
$('#luoghi').innerHTML=Object.keys(luoghi).sort((a,b)=>PL[a][0].localeCompare(PL[b][0],'it')).map(k=>ixd(PL[k][0],luoghi[k],` <a class="hmx" href="${HM}${PL[k][4]||k}/${PL[k][3]}" target="_blank" rel="noopener">HOLOMAP →</a>`)).join('');

