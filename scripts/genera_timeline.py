#!/usr/bin/env python3
"""Timeline canonica: costruisce timeline/cronologia-star-wars.html e le pagine delle singole opere
(timeline/<opera>/index.html) dai dati in timeline/dati/ e dal modello timeline/sorgente/pagina.html.

Dati:
  opere.json            le opere (id stabili: i link da Cronache e HOLOMAP usano #opera-<id>, non cambiarli)
  ere.json              le ere (colore, simbolo)
  clone-wars-episodi.json, contenuti-fumetti.json, raccolte-one-shot.json, copertine-originali.json
  link-cronache.json    opera -> capitoli delle Cronache (rigenerato qui da cronache/js/dati/opere.js, blocco WATCH, e dai titoli in cronache/index.html)
  link-holomap.json     opera -> sistemi di HOLOMAP (rigenerato qui da holomap/data/core.json, tlw/ap)
Campi facoltativi delle opere: uscita "AAAA-MM" (sezione «In arrivo in Italia»), prossimo {d, t} (prossimo volume).
Uso: python3 scripts/genera_timeline.py"""
import shutil, html, json, os, re, subprocess, sys, unicodedata

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = os.path.join(RADICE, 'timeline')
D = os.path.join(TL, 'dati')
SITO = 'https://cambusadelfalcon.it'
URL = f'{SITO}/timeline/cronologia-star-wars.html'
e = html.escape
carica = lambda n: json.load(open(os.path.join(D, n), encoding='utf-8'))

TIPO = {'film': 'Film', 'serie': 'Serie TV', 'animazione': 'Serie animata', 'corto': 'Corto', 'romanzo': 'Romanzo',
        'fumetto': 'Fumetto', 'gioco': 'Videogioco', 'manga': 'Manga', 'audiolibro': 'Audiolibro'}

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip('-')

def link_cronache(O):
    """dal blocco WATCH delle Cronache: per ogni opera i capitoli in cui compare nel «dove vederlo»"""
    p = os.path.join(RADICE, 'cronache', 'index.html')
    if not os.path.exists(p): return carica('link-cronache.json')
    cr = open(p, encoding='utf-8').read()
    # the WATCH block lives in its own file (see CLAUDE.md)
    op = open(os.path.join(RADICE, 'cronache', 'js', 'dati', 'opere.js'), encoding='utf-8').read()
    i = op.find('const WATCH=')
    if i < 0: sys.exit('WATCH block not found in cronache/js/dati/opere.js')
    j = i + len('const WATCH='); k = j; dep = 0; ins = None
    while True:
        c = op[k]
        if ins:
            if c == '\\': k += 2; continue
            if c == ins: ins = None
        elif c in '"\'`': ins = c
        elif c in '{[': dep += 1
        elif c in '}]':
            dep -= 1
            if dep == 0: k += 1; break
        k += 1
    W = json.loads(subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(' + op[j:k] + '))'], capture_output=True, text=True, check=True).stdout)
    secs = [(m.start(), m.group(1)) for m in re.finditer(r'<section class="view[^"]*" id="v-([^"]+)"', cr)]
    tit = {}
    for n, (a, ch) in enumerate(secs):
        b = secs[n + 1][0] if n + 1 < len(secs) else len(cr)
        m = re.search(r'<h1[^>]*>(.*?)</h1>', cr[a:b], re.S)
        tit[ch] = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ch
    ids = {o['id'] for o in O}; mp = {}
    for ch, L in W.items():
        for w in L:
            if not w or not w[0]: continue
            oid = w[0] if w[0] in ids else next((o['id'] for o in O if o['id'].startswith(w[0] + '-')), None)
            if not oid: continue
            mp.setdefault(oid, [])
            if ch not in [x[0] for x in mp[oid]]: mp[oid].append([ch, tit.get(ch, ch)])
    json.dump(mp, open(os.path.join(D, 'link-cronache.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return mp

def link_holomap():
    p = os.path.join(RADICE, 'holomap', 'data', 'core.json')
    if not os.path.exists(p): return carica('link-holomap.json')
    c = json.load(open(p, encoding='utf-8')); tlw = c.get('tlw', []); mp = {}
    for s in c['systems']:
        for i in s.get('ap') or []:
            if i < len(tlw):
                url = f"/holomap/{s['id']}/" if s.get('open') and os.path.exists(os.path.join(RADICE, 'holomap', s['id'], 'index.html')) else f"/holomap/#{s['id']}"
                mp.setdefault(tlw[i][0], []).append([s['name'], url])
    for k in mp: mp[k].sort()
    json.dump(mp, open(os.path.join(D, 'link-holomap.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return mp

def indirizzi(O):
    """indirizzo leggibile per ogni opera: /timeline/<titolo>/ (con stagione o dettaglio se il titolo si ripete)"""
    visti = {}; out = {}
    # nomi già usati da cartelle e file della timeline che non sono pagine delle opere
    riservati = {x for x in os.listdir(TL) if not os.path.exists(os.path.join(TL, x, '.opera'))}
    for o in O:
        base = slug(o['ti'])
        if base in visti or base in riservati:
            extra = slug(o.get('stagioni') or o.get('dettaglio') or '') or slug(etich(o) or '') or o['id'].rsplit('-', 1)[-1]
            base = f'{base}-{extra}'
        n = 2; b0 = base
        while base in visti or base in riservati:
            base = f'{b0}-{n}'; n += 1
        visti[base] = o['id']; out[o['id']] = base
    return out

def tipo(o):
    if o['t'] != 'animazione': return o['t']
    return 'corto' if re.match(r'^Tales of the\b', o['ti'], re.I) else 'serie'

def etich(o): return o.get('tipoLabel') or TIPO.get(o['t'])

CARICA = r'''<script>
/* carica la timeline normale già su questa opera (la scheda si apre come con un clic) */
(function(){var id=document.documentElement.dataset.opera;
 fetch('../cronologia-star-wars.html').then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){
  var tieni=[].map.call(document.head.querySelectorAll('title,meta[name=description],meta[name=robots],link[rel=canonical],meta[property^="og:"],meta[name^="twitter:"],script[type="application/ld+json"]'),function(x){return x.outerHTML}).join('');
  h=h.replace(/<title>[\s\S]*?<\/title>/i,'').replace(/<link rel="canonical"[^>]*>/gi,'').replace(/<meta name="description"[^>]*>/gi,'')
     .replace(/<meta property="og:[^"]*"[^>]*>/gi,'').replace(/<meta name="twitter:[^"]*"[^>]*>/gi,'').replace(/<meta name="robots"[^>]*>/gi,'')
     .replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/gi,'').replace(/<base[^>]*>/gi,'').replace(/<html[^>]*>/i,function(m){return m+'<base href="../">'+tieni});
  try{history.replaceState(null,'',location.pathname+'#opera-'+id)}catch(e){}
  document.open();document.write(h);document.close();
 }).catch(function(){location.replace('../cronologia-star-wars.html#opera-'+id)});
})();
</script>'''

def breve(t, n=158):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n][:t[:n].rfind(' ')].rstrip(',;:') + '…'

def pagina_opera(o, ere, cr, hm, img):
    era = ere.get(o['e'], {}).get('nome', '')
    t_ = f"{o['ti']}: dove si colloca nella cronologia di Star Wars · Timeline"
    desc = breve(f"{o['ti']} ({etich(o)}, {o['rl']}): {o['yl']}, {era}. {o.get('n','')}")
    url = f"{SITO}/timeline/{PAG[o['id']]}/"
    og = f"{SITO}/timeline/{img}" if img else f"{SITO}/timeline/anteprima.jpg"
    ld = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": t_, "url": url, "inLanguage": "it", "description": desc, "image": og,
                      "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": f"{SITO}/"}},
                     {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                         {"@type": "ListItem", "position": 1, "name": "Timeline canonica di Star Wars", "item": URL},
                         {"@type": "ListItem", "position": 2, "name": o['ti'], "item": url}]}], ensure_ascii=False).replace('</', '<\\/')
    corpo = f"<h1>{e(o['ti'])}</h1><p>{e(etich(o))}, uscito in Italia nel {e(o['rl'])}. Nella cronologia di Star Wars: {e(o['yl'])}, {e(era)}.</p>"
    if o.get('n'): corpo += f"<p>{e(o['n'])}</p>"
    if cr.get(o['id']): corpo += '<h2>Nelle Cronache della Galassia</h2><ul>' + ''.join(f'<li><a href="/cronache/#{e(c)}">{e(n)}</a></li>' for c, n in cr[o['id']]) + '</ul>'
    if hm.get(o['id']): corpo += '<h2>Luoghi su HOLOMAP</h2><ul>' + ''.join(f'<li><a href="{e(u)}">{e(n)}</a></li>' for n, u in hm[o['id']][:30]) + '</ul>'
    corpo += f'<p><a href="../cronologia-star-wars.html#opera-{e(o["id"])}">Apri {e(o["ti"])} nella timeline</a></p>'
    return f'''<!doctype html>
<html lang="it" data-opera="{e(o['id'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(t_)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cambusa del Falcon">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="{e(t_)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<script type="application/ld+json">{ld}</script>
<style>html,body{{margin:0;background:#03070d}}.carica{{position:fixed;inset:0;display:grid;place-items:center;font:12px 'Oxanium',system-ui,sans-serif;letter-spacing:.4em;color:#7fa9bd;text-transform:uppercase}}
.porta{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}}</style>
</head>
<body>
<div class="carica">Apertura degli archivi…</div>
<article class="porta">{corpo}</article>
{CARICA}
</body>
</html>
'''

def immagine(o, orig):
    if not o.get('img'): return ''
    if o['img'] in orig or os.path.exists(os.path.join(TL, 'immagini', o['img'])): return 'immagini/' + o['img']
    b = re.sub(r'\.[^.]+$', '', o['img'])
    return f'copertine/f-{b}.webp' if os.path.exists(os.path.join(TL, 'copertine', f'f-{b}.webp')) else f'copertine/r-{b}.webp'

PAG = {}

def main():
    global PAG
    O = carica('opere.json'); E = carica('ere.json')
    ids = [o['id'] for o in O]
    if len(ids) != len(set(ids)): sys.exit('id ripetuti in opere.json')
    cr = link_cronache(O); hm = link_holomap()
    PAG = indirizzi(O)
    orig = set(carica('copertine-originali.json'))
    au = carica('autori.json')  # 22/12/2026: autore, regia, ideatori o sviluppo di ogni opera (da Wookieepedia)
    coll = dict(CR=cr, HM=hm, PAGINE={k: f'/timeline/{v}/' for k, v in PAG.items()}, AU={k: v for k, v in au.items() if k in set(ids)})
    t = 'Timeline Star Wars in ordine cronologico: film, serie, libri e fumetti · Cambusa del Falcon'
    d = 'La cronologia canonica di Star Wars in italiano: film, serie TV, romanzi, fumetti e videogiochi in ordine cronologico, era per era, con le prossime uscite italiane.'
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": t, "url": URL, "inLanguage": "it", "description": d,
                     "image": f"{SITO}/timeline/anteprima.jpg", "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": f"{SITO}/"}}, ensure_ascii=False).replace('</', '<\\/')
    testa = (f'<title>{e(t)}</title>\n<meta name="description" content="{e(d)}">\n<link rel="canonical" href="{URL}">\n'
             '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Cambusa del Falcon">\n<meta property="og:locale" content="it_IT">\n'
             f'<meta property="og:title" content="{e(t)}">\n<meta property="og:description" content="{e(d)}">\n<meta property="og:url" content="{URL}">\n'
             f'<meta property="og:image" content="{SITO}/timeline/anteprima.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
             '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">\n'
             f'<script type="application/ld+json">{ld}</script>')
    # elenco nascosto (per Google e lettori di schermo): ogni opera con il link alla sua pagina
    nasc = '<nav class="sr" aria-label="Tutte le opere">' + ''.join(
        f'<a href="{e(PAG[o["id"]])}/">{e(o["ti"])} ({e(o["yl"])})</a> ' for o in O) + '</nav>'
    tpl = open(os.path.join(TL, 'sorgente', 'pagina.html'), encoding='utf-8').read()
    agg = open(os.path.join(TL, 'sorgente', 'aggiunte.html'), encoding='utf-8').read()
    # lo stile delle aggiunte va in testa (niente lampo del vecchio aspetto), il resto in fondo
    k = agg.index('</style>') + len('</style>')
    agg_css, agg = agg[:k], agg[k:]
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    for seg in ('<!--TESTATA-->', '<!--BLOCCO_NASCOSTO-->', '<!--AGGIUNTE-->', '<!--AGGIUNTE_CSS-->', '/*OPERE*/', '/*COLLEGAMENTI*/'):
        if tpl.count(seg) != 1: sys.exit('segnaposto mancante nel modello: ' + seg)
    out = (tpl.replace('<!--TESTATA-->', testa).replace('<!--BLOCCO_NASCOSTO-->', nasc).replace('<!--AGGIUNTE_CSS-->', agg_css).replace('<!--AGGIUNTE-->', agg)
              .replace('/*OPERE*/', j(O)).replace('/*COLLEGAMENTI*/', j(coll)))
    open(os.path.join(TL, 'cronologia-star-wars.html'), 'w', encoding='utf-8').write(out)
    for x in os.listdir(TL):
        if os.path.exists(os.path.join(TL, x, '.opera')): shutil.rmtree(os.path.join(TL, x))
    ere = {x['id']: x for x in E}
    for o in O:
        d_ = os.path.join(TL, PAG[o['id']]); os.makedirs(d_, exist_ok=True)
        open(os.path.join(d_, 'index.html'), 'w', encoding='utf-8').write(pagina_opera(o, ere, cr, hm, immagine(o, orig)))
        open(os.path.join(d_, '.opera'), 'w').write('generata da scripts/genera_timeline.py\n')
    aggiorna_sitemap(O)
    print(f'timeline: {len(O)} opere, {len(cr)} con capitoli delle Cronache, {len(hm)} con luoghi di HOLOMAP, {len(PAG)} pagine')

def aggiorna_sitemap(O):
    p = os.path.join(RADICE, 'sitemap.xml'); x = open(p, encoding='utf-8').read()
    A, B = '  <!-- opere della timeline: inizio (scripts/genera_timeline.py) -->', '  <!-- opere della timeline: fine -->'
    oggi = __import__('datetime').date.today().isoformat()
    righe = ''.join(f'  <url><loc>{SITO}/timeline/{PAG[o["id"]]}/</loc><lastmod>{oggi}</lastmod></url>\n' for o in sorted(O, key=lambda o: PAG[o['id']]))
    blocco = A + '\n' + righe + B
    if A in x: x = x[:x.index(A)] + blocco + x[x.index(B) + len(B):]
    else: x = x.replace('</urlset>', blocco + '\n</urlset>')
    open(p, 'w', encoding='utf-8').write(x)

if __name__ == '__main__':
    main()
