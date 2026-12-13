#!/usr/bin/env python3
"""Indirizzi diretti dei sistemi esplorabili: holomap/<id>/index.html (italiano) e en/holomap/<id>/index.html (inglese).
Ogni file e' piccolo: titolo, descrizione e testo della scheda (per Google), poi carica la mappa
normale di HOLOMAP gia' sul sistema con la scheda aperta (come un clic). Legge holomap/data/*.json.
L'inglese legge holomap/data/en/*.json (scripts/i18n/dati_en.py). Le due versioni si indicano a vicenda (hreflang).
Uso: python3 scripts/porte_sistemi.py [id ...]   (senza id: tutti i sistemi esplorabili, in entrambe le lingue)"""
import json, os, sys, html, re

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HM = os.path.join(RADICE, 'holomap')
SITO = 'https://cambusadelfalcon.it'
def carica(lingua):
    d = os.path.join(HM, 'data', 'en') if lingua == 'en' else os.path.join(HM, 'data')
    return (json.load(open(os.path.join(d, 'core.json'))), json.load(open(os.path.join(d, 'cards.json')))['sysCards'],
            json.load(open(os.path.join(d, 'views.json')))['sysViews'])
CORE, CARDS, VIEWS = carica('it')
IMG = json.load(open(os.path.join(HM, 'data/images.json')))
EN = carica('en') if os.path.exists(os.path.join(HM, 'data', 'en', 'core.json')) else None
SETT = {s['id']: s['name'] for s in CORE['sectors']}
e = html.escape
SISTEMI = [s for s in CORE['systems'] if s.get('open') and s['id'] in VIEWS]
PER_ID = {s['id']: s for s in SISTEMI}
RISERVATI = set(os.listdir(HM)) | {'en'}
HM_EN = os.path.join(RADICE, 'en', 'holomap')
RISERVATI_EN = set(os.listdir(HM_EN)) if os.path.isdir(HM_EN) else set()
REG_EN = {'Nucleo Profondo': 'the Deep Core', 'Mondi del Nucleo': 'the Core Worlds', 'Colonie': 'the Colonies', 'Orlo Interno': 'the Inner Rim',
          'Regione di Espansione': 'the Expansion Region', 'Orlo Intermedio': 'the Mid Rim', 'Orlo Esterno': 'the Outer Rim',
          'Spazio Selvaggio': 'Wild Space', 'Regioni Ignote': 'the Unknown Regions', 'Spazio Hutt': 'Hutt Space'}
PREP = {'Nucleo Profondo': 'nel', 'Mondi del Nucleo': 'nei', 'Colonie': 'nelle', 'Orlo Interno': "nell'", 'Regione di Espansione': 'nella',
        'Orlo Intermedio': "nell'", 'Orlo Esterno': "nell'", 'Spazio Selvaggio': 'nello', 'Regioni Ignote': 'nelle', 'Spazio Hutt': 'nello'}

def info_val(info, etichetta):
    for gruppo in (info or {}).values():
        for k, v in gruppo:
            if k.lower() == etichetta.lower(): return v
    return None

REG_FLAG = [('deep', 'Nucleo Profondo'), ('core', 'Mondi del Nucleo'), ('col', 'Colonie'), ('inn', 'Orlo Interno'), ('exp', 'Regione di Espansione'),
            ('mid', 'Orlo Intermedio'), ('outer', 'Orlo Esterno'), ('hutt', 'Spazio Hutt'), ('wild', 'Spazio Selvaggio'), ('unk', 'Regioni Ignote')]

def dove(s, card):
    vi = VIEWS[s['id']].get('info')
    reg = info_val(card.get('info'), 'Regione') or info_val(vi, 'Regione') or next((n for k, n in REG_FLAG if s.get(k) is True), None)
    sett = info_val(card.get('info'), 'Settore') or info_val(vi, 'Settore') or SETT.get(s.get('sector'))
    p = []
    if reg:
        pr = PREP.get(reg); p.append((pr + reg if pr.endswith("'") else f'{pr} {reg}') if pr else f'nella regione {reg}')
    if sett: p.append(f'nel settore {sett}')
    if s.get('grid'): p.append(f'nel quadrante {s["grid"]} della Griglia Galattica Standard')
    return f'{s["name"]} si trova ' + ', '.join(p) + '.' if p else ''

def dove_en(s_it, s_en, card_en, view_en):
    """stessa frase di dove(), in inglese: regione e settore dai dati inglesi (righe Region/Sector), poi dalle bandierine"""
    vi = view_en.get('info')
    reg = info_val(card_en.get('info'), 'Region') or info_val(vi, 'Region')
    if not reg:
        it = next((n for k, n in REG_FLAG if s_it.get(k) is True), None)
        reg = REG_EN.get(it)
    elif not reg.startswith(('the ', 'Wild', 'Hutt')) and reg in ('Deep Core', 'Core Worlds', 'Colonies', 'Inner Rim', 'Expansion Region', 'Mid Rim', 'Outer Rim', 'Unknown Regions'):
        reg = 'the ' + reg
    sett = info_val(card_en.get('info'), 'Sector') or info_val(vi, 'Sector')
    p = []
    if reg: p.append(f'in {reg}')
    if sett: p.append(f'in the {sett} sector' if 'sector' not in sett.lower() else f'in {sett}')
    if s_it.get('grid'): p.append(f'in grid square {s_it["grid"]} of the Standard Galactic Grid')
    return f'{s_en["name"]} is located ' + ', '.join(p) + '.' if p else ''

def _slug(t):
    import unicodedata
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()).strip('-')

def principale(sid, view):
    """il corpo che dà il nome alla pagina (Tatooine nel sistema Tatoo, Corellia nel sistema Corellian), se diverso dal sistema"""
    def giro(bs):
        for b in bs or []:
            if sid in (_slug(b.get('name', '')), _slug(b.get('nit', '') or '')): return b.get('name')
            r = giro(b.get('moons'))
            if r: return r
    return giro(view.get('bodies'))

def corto(s, card):
    """«Coruscant: Mondi del Nucleo, settore Corusca, quadrante L-9.» per l'inizio della descrizione nei risultati"""
    vi = VIEWS[s['id']].get('info')
    reg = info_val(card.get('info'), 'Regione') or info_val(vi, 'Regione') or next((n for k, n in REG_FLAG if s.get(k) is True), None)
    sett = info_val(card.get('info'), 'Settore') or info_val(vi, 'Settore') or SETT.get(s.get('sector'))
    p = [x for x in (reg, sett and f'settore {sett}', s.get('grid') and f'quadrante {s["grid"]}') if x]
    return f'{s["name"]}: ' + ', '.join(p) + '.' if p else ''

def corto_en(s_it, s_en, card_en, view_en):
    vi = view_en.get('info')
    reg = info_val(card_en.get('info'), 'Region') or info_val(vi, 'Region') or (REG_EN.get(next((n for k, n in REG_FLAG if s_it.get(k) is True), None)) or '').replace('the ', '', 1) or None
    sett = info_val(card_en.get('info'), 'Sector') or info_val(vi, 'Sector')
    p = [x for x in (reg, sett and (sett if 'sector' in sett.lower() else f'{sett} sector'), s_it.get('grid') and f'grid square {s_it["grid"]}') if x]
    return f'{s_en["name"]}: ' + ', '.join(p) + '.' if p else ''

def breve(t, n=158):
    t = re.sub(r'\s+', ' ', (t or '').split('\n')[0]).strip()
    return t if len(t) <= n else t[:n][:t[:n].rfind(' ')].rstrip(',;:') + '…'

def foto(s):
    for b in VIEWS[s['id']].get('bodies', []):
        k = (b.get('img') or {}).get('p')
        v = IMG.get(k) if k else None
        if v and os.path.exists(os.path.join(HM, v)): return v
    return None

CARICA_IT = r'''<script>
/* carica la mappa normale di HOLOMAP gia' su questo sistema (la scheda si apre come con un clic) */
(function(){var id=document.documentElement.dataset.sistema;
 if(!location.hash)try{history.replaceState(null,'',location.pathname+location.search+'#'+id+'/ferma')}catch(e){}
 fetch('../index.html').then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){
  var tieni=[].map.call(document.head.querySelectorAll('title,meta[name=description],meta[name=robots],link[rel=canonical],link[rel=alternate],meta[property^="og:"],meta[name^="twitter:"],script[type="application/ld+json"]'),function(x){return x.outerHTML}).join('');
  h=h.replace(/<title>[\s\S]*?<\/title>/i,'').replace(/<link rel="canonical"[^>]*>/gi,'').replace(/<meta name="description"[^>]*>/gi,'')
     .replace(/<link rel="alternate"[^>]*>/gi,'').replace(/<meta property="og:[^"]*"[^>]*>/gi,'').replace(/<meta name="twitter:[^"]*"[^>]*>/gi,'')
     .replace(/<meta name="robots"[^>]*>/gi,'').replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/gi,'').replace(/<base[^>]*>/gi,'').replace(/<html[^>]*>/i,function(m){return m+'<base href="BASE">'+tieni});
  document.open();document.write(h);document.close();
 }).catch(function(){location.replace('../#'+id)});
})();
</script>'''
CARICA = {'it': CARICA_IT.replace('BASE', '../'), 'en': CARICA_IT.replace('BASE', '../../../holomap/')}

def alternate(sid):
    return (f'<link rel="alternate" hreflang="it" href="{SITO}/holomap/{sid}/">\n'
            f'<link rel="alternate" hreflang="en" href="{SITO}/en/holomap/{sid}/">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITO}/en/holomap/{sid}/">')

TESTI = {'it': dict(lang='it', titolo='{n}: dove si trova nella galassia di Star Wars · HOLOMAP', mappa='Mappa della galassia di Star Wars', home='{s}/holomap/', carica='Accensione del proiettore…',
                    apri='Apri {n} nella mappa di HOLOMAP', url='{s}/holomap/{i}/', og_locale='it_IT'),
         'en': dict(lang='en', titolo='{n}: location on the Star Wars galaxy map · HOLOMAP', mappa='Star Wars Galaxy Map', home='{s}/en/holomap/', carica='Powering up the holoprojector…',
                    apri='Open {n} in the HOLOMAP galaxy map', url='{s}/en/holomap/{i}/', og_locale='en_US')}

def porta(s, lingua='it'):
    T = TESTI[lingua]
    if lingua == 'en':
        core_en, cards_en, views_en = EN
        s_en = next(x for x in core_en['systems'] if x['id'] == s['id'])
        card = cards_en.get(s['id']) or {}
        sid, nome = s['id'], s_en['name']
        pr = principale(sid, views_en[sid])
        if pr and _slug(pr) != _slug(nome):
            desc0 = (cards_en.get(sid) or {}).get('desc') or views_en[sid].get('desc') or ''
            f0 = foto(s)
            return pagina(T, sid, pr, breve(f'{pr}, {corto_en(s, s_en, cards_en.get(sid) or {}, views_en[sid]).replace(": ", " system: ", 1)} ' + desc0),
                          T['url'].format(s=SITO, i=sid), (f'{SITO}/holomap/{f0}' if f0 else f'{SITO}/holomap/anteprima.jpg'),
                          dove_en(s, s_en, cards_en.get(sid) or {}, views_en[sid]),
                          ''.join(f'<p>{e(x.strip())}</p>' for x in desc0.split('\n') if x.strip()), 'en')
        desc = card.get('desc') or views_en[sid].get('desc') or ''
        d = dove_en(s, s_en, card, views_en[sid])
        meta = breve(corto_en(s, s_en, card, views_en[sid]) + ' ' + desc)
        url = T['url'].format(s=SITO, i=sid)
        f = foto(s); og = f'{SITO}/holomap/{f}' if f else f'{SITO}/holomap/anteprima.jpg'
        testo = ''.join(f'<p>{e(x.strip())}</p>' for x in desc.split('\n') if x.strip())
        return pagina(T, sid, nome, meta, url, og, d, testo, 'en')
    return porta_it(s)

def ld(T, sid, nome, meta, url, og, lingua):
    """dati strutturati: la pagina, il percorso (HOLOMAP > sistema) e il luogo descritto"""
    home = T['home'].format(s=SITO)
    dati = [{"@context": "https://schema.org", "@type": "WebPage", "name": T['titolo'].format(n=nome), "url": url, "inLanguage": lingua,
             "description": meta, "image": og, "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": f"{SITO}/"},
             "about": {"@type": "Place", "name": nome, "description": meta}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "HOLOMAP · " + T['mappa'], "item": home},
                {"@type": "ListItem", "position": 2, "name": nome, "item": url}]}]
    return json.dumps(dati, ensure_ascii=False).replace('</', '<\\/')

def nome_pagina(s, lingua='it'):
    """il nome con cui la pagina del sistema si presenta (Tatooine per il sistema Tatoo), come in porta()"""
    if lingua == 'en':
        core_en, _, views_en = EN
        nome = next(x for x in core_en['systems'] if x['id'] == s['id'])['name']
        pr = principale(s['id'], views_en[s['id']])
    else:
        nome, pr = s['name'], principale(s['id'], VIEWS[s['id']])
    return pr if pr and _slug(pr) != _slug(nome) else nome

# Pietro (13/12/2026): link fra le pagine dei sistemi, solo nel blocco nascosto (per Google), il sito resta com'e'
ROTTE = {'it': CORE['routes'], 'en': EN[0]['routes'] if EN else CORE['routes']}
LINK_T = {'it': dict(vicini='Sistemi vicini', rotte='Iperrotte', mappa='Mappa completa della galassia di Star Wars'),
          'en': dict(vicini='Nearby systems', rotte='Hyperlanes', mappa='Full Star Wars galaxy map')}
_NOMI = {}
def _nome(sid, lingua):
    k = (sid, lingua)
    if k not in _NOMI: _NOMI[k] = nome_pagina(PER_ID[sid], lingua)
    return _NOMI[k]

def collegamenti(sid, lingua='it', n_vicini=6, n_rotta=8):
    s = PER_ID[sid]; L = LINK_T[lingua]
    lista = lambda ids: '<ul>' + ''.join(f'<li><a href="../{i}/">{e(_nome(i, lingua))}</a></li>' for i in ids) + '</ul>'
    vicini = sorted((x for x in SISTEMI if x['id'] != sid), key=lambda x: (x['x'] - s['x']) ** 2 + (x['y'] - s['y']) ** 2)[:n_vicini]
    h = f'<h2>{e(L["vicini"])}</h2>' + lista([x['id'] for x in vicini])
    viste, r_h = set(), ''
    for r in ROTTE[lingua]:
        sids = r.get('sids') or []
        if sid not in sids or r['name'] in viste: continue
        viste.add(r['name'])
        k = sids.index(sid)
        altri = [i for i in sorted(sids, key=lambda i: abs(sids.index(i) - k)) if i != sid and i in PER_ID][:n_rotta]
        if altri: r_h += f'<h3>{e(r["name"])}</h3>' + lista(altri)
    if r_h: h += f'<h2>{e(L["rotte"])}</h2>' + r_h
    return h + f'<p><a href="../">{e(L["mappa"])}</a></p>'

def pagina(T, sid, nome, meta, url, og, d, testo, lingua):
    return f'''<!doctype html>
<html lang="{T['lang']}" data-sistema="{sid}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(T['titolo'].format(n=nome))}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
{alternate(sid)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cambusa del Falcon">
<meta property="og:locale" content="{T['og_locale']}">
<meta property="og:title" content="{e(T['titolo'].format(n=nome))}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<script type="application/ld+json">{ld(T, sid, nome, meta, url, og, lingua)}</script>
<style>html,body{{margin:0;background:#03070d}}.carica{{position:fixed;inset:0;display:grid;place-items:center;font:12px 'Oxanium','Rajdhani','Segoe UI',system-ui,sans-serif;letter-spacing:.4em;color:#7fa9bd;text-transform:uppercase}}
/* il testo della scheda resta nella pagina per i motori di ricerca; chi visita vede solo il caricamento della mappa, poi la stessa scheda */
.porta{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}}</style>
</head>
<body>
<div class="carica">{e(T['carica'])}</div>
<article class="porta"><h1>{e(nome)}</h1><p>{e(d)}</p>{testo}<p><a href="../#{sid}">{e(T['apri'].format(n=nome))}</a></p>{collegamenti(sid, lingua)}</article>
{CARICA[lingua]}
</body>
</html>
'''

def porta_it(s):
    sid, nome = s['id'], s['name']
    card = CARDS.get(sid) or {}
    pr = principale(sid, VIEWS[sid])
    if pr and _slug(pr) != _slug(nome):   # la pagina porta il nome del pianeta famoso; il sistema va nella descrizione
        desc0 = card.get('desc') or VIEWS[sid].get('desc') or ''
        return pagina(TESTI['it'], sid, pr, breve(f'{pr}, sistema {corto(s, card)} ' + desc0), f'{SITO}/holomap/{sid}/',
                      (f'{SITO}/holomap/{foto(s)}' if foto(s) else f'{SITO}/holomap/anteprima.jpg'), dove(s, card),
                      ''.join(f'<p>{e(x.strip())}</p>' for x in desc0.split('\n') if x.strip()), 'it')
    desc = card.get('desc') or VIEWS[sid].get('desc') or ''
    d = dove(s, card)
    meta = breve(corto(s, card) + ' ' + desc)
    url = f'{SITO}/holomap/{sid}/'
    f = foto(s); og = f'{SITO}/holomap/{f}' if f else f'{SITO}/holomap/anteprima.jpg'
    testo = ''.join(f'<p>{e(x.strip())}</p>' for x in desc.split('\n') if x.strip())
    return pagina(TESTI['it'], sid, nome, meta, url, og, d, testo, 'it')

def main():
    scelti = sys.argv[1:] or [s['id'] for s in SISTEMI]
    for sid in scelti:
        if sid not in PER_ID: sys.exit('non esplorabile o inesistente: ' + sid)
        if sid in RISERVATI and not os.path.exists(os.path.join(HM, sid, '.porta')): sys.exit('nome gia\' usato da una cartella della mappa: ' + sid)
        d = os.path.join(HM, sid); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(porta(PER_ID[sid]))
        open(os.path.join(d, '.porta'), 'w').write('generata da scripts/porte_sistemi.py\n')
        if EN:
            if sid in RISERVATI_EN and not os.path.exists(os.path.join(HM_EN, sid, '.porta')): sys.exit('nome gia\' usato in en/holomap: ' + sid)
            d = os.path.join(HM_EN, sid); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w').write(porta(PER_ID[sid], 'en'))
            open(os.path.join(d, '.porta'), 'w').write('generata da scripts/porte_sistemi.py\n')
    print(f'{len(scelti)} indirizzi scritti su {len(SISTEMI)} sistemi esplorabili' + (' (italiano e inglese)' if EN else ''))
    if not sys.argv[1:]: aggiorna_sitemap()

def aggiorna_sitemap():
    """rigenera nella sitemap il blocco dei sistemi (tra i due commenti), lasciando il resto com'e'"""
    p = os.path.join(RADICE, 'sitemap.xml'); x = open(p).read()
    A, B = '  <!-- sistemi di HOLOMAP: inizio (scripts/porte_sistemi.py) -->', '  <!-- sistemi di HOLOMAP: fine -->'
    oggi = __import__('datetime').date.today().isoformat()
    righe = [f'  <url><loc>{SITO}/holomap/{s["id"]}/</loc><lastmod>{oggi}</lastmod></url>\n' for s in sorted(SISTEMI, key=lambda s: s['id'])]
    if EN:
        righe.insert(0, f'  <url><loc>{SITO}/en/holomap/</loc><lastmod>{oggi}</lastmod></url>\n')
        righe += [f'  <url><loc>{SITO}/en/holomap/{s["id"]}/</loc><lastmod>{oggi}</lastmod></url>\n' for s in sorted(SISTEMI, key=lambda s: s['id'])]
    blocco = A + '\n' + ''.join(righe) + B
    if A in x: x = x[:x.index(A)] + blocco + x[x.index(B) + len(B):]
    else: x = x.replace('</urlset>', blocco + '\n</urlset>')
    open(p, 'w').write(x)
    print('sitemap:', x.count('<url>'), 'indirizzi')

if __name__ == '__main__':
    main()
