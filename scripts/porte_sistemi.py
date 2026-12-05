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
  var tieni=[].map.call(document.head.querySelectorAll('title,meta[name=description],link[rel=canonical],link[rel=alternate],meta[property^="og:"],meta[name^="twitter:"]'),function(x){return x.outerHTML}).join('');
  h=h.replace(/<title>[\s\S]*?<\/title>/i,'').replace(/<link rel="canonical"[^>]*>/gi,'').replace(/<meta name="description"[^>]*>/gi,'')
     .replace(/<link rel="alternate"[^>]*>/gi,'').replace(/<meta property="og:[^"]*"[^>]*>/gi,'').replace(/<meta name="twitter:[^"]*"[^>]*>/gi,'')
     .replace(/<base[^>]*>/gi,'').replace(/<html[^>]*>/i,function(m){return m+'<base href="BASE">'+tieni});
  document.open();document.write(h);document.close();
 }).catch(function(){location.replace('../#'+id)});
})();
</script>'''
CARICA = {'it': CARICA_IT.replace('BASE', '../'), 'en': CARICA_IT.replace('BASE', '../../../holomap/')}

def alternate(sid):
    return (f'<link rel="alternate" hreflang="it" href="{SITO}/holomap/{sid}/">\n'
            f'<link rel="alternate" hreflang="en" href="{SITO}/en/holomap/{sid}/">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITO}/en/holomap/{sid}/">')

TESTI = {'it': dict(lang='it', titolo='{n} · HOLOMAP, mappa della galassia di Star Wars', carica='Accensione del proiettore…',
                    apri='Apri {n} nella mappa di HOLOMAP', url='{s}/holomap/{i}/', og_locale='it_IT'),
         'en': dict(lang='en', titolo='{n} · HOLOMAP, Star Wars galaxy map', carica='Powering up the holoprojector…',
                    apri='Open {n} in the HOLOMAP galaxy map', url='{s}/en/holomap/{i}/', og_locale='en_US')}

def porta(s, lingua='it'):
    T = TESTI[lingua]
    if lingua == 'en':
        core_en, cards_en, views_en = EN
        s_en = next(x for x in core_en['systems'] if x['id'] == s['id'])
        card = cards_en.get(s['id']) or {}
        sid, nome = s['id'], s_en['name']
        desc = card.get('desc') or views_en[sid].get('desc') or ''
        d = dove_en(s, s_en, card, views_en[sid])
        meta = breve(desc) or d
        url = T['url'].format(s=SITO, i=sid)
        f = foto(s); og = f'{SITO}/holomap/{f}' if f else f'{SITO}/holomap/anteprima.jpg'
        testo = ''.join(f'<p>{e(x.strip())}</p>' for x in desc.split('\n') if x.strip())
        return pagina(T, sid, nome, meta, url, og, d, testo, 'en')
    return porta_it(s)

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
<meta property="og:title" content="{e(nome)} · HOLOMAP">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<style>html,body{{margin:0;background:#03070d}}.carica{{position:fixed;inset:0;display:grid;place-items:center;font:12px 'Oxanium','Rajdhani','Segoe UI',system-ui,sans-serif;letter-spacing:.4em;color:#7fa9bd;text-transform:uppercase}}
/* il testo della scheda resta nella pagina per i motori di ricerca; chi visita vede solo il caricamento della mappa, poi la stessa scheda */
.porta{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}}</style>
</head>
<body>
<div class="carica">{e(T['carica'])}</div>
<article class="porta"><h1>{e(nome)}</h1><p>{e(d)}</p>{testo}<p><a href="../#{sid}">{e(T['apri'].format(n=nome))}</a></p></article>
{CARICA[lingua]}
</body>
</html>
'''

def porta_it(s):
    sid, nome = s['id'], s['name']
    card = CARDS.get(sid) or {}
    desc = card.get('desc') or VIEWS[sid].get('desc') or ''
    d = dove(s, card)
    meta = breve(desc) or d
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
    righe = [f'  <url><loc>{SITO}/holomap/{s["id"]}/</loc></url>\n' for s in sorted(SISTEMI, key=lambda s: s['id'])]
    if EN:
        righe.insert(0, f'  <url><loc>{SITO}/en/holomap/</loc></url>\n')
        righe += [f'  <url><loc>{SITO}/en/holomap/{s["id"]}/</loc></url>\n' for s in sorted(SISTEMI, key=lambda s: s['id'])]
    blocco = A + '\n' + ''.join(righe) + B
    if A in x: x = x[:x.index(A)] + blocco + x[x.index(B) + len(B):]
    else: x = x.replace('</urlset>', blocco + '\n</urlset>')
    open(p, 'w').write(x)
    print('sitemap:', x.count('<url>'), 'indirizzi')

if __name__ == '__main__':
    main()
