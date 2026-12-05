#!/usr/bin/env python3
"""Indirizzi diretti dei sistemi esplorabili: holomap/<id>/index.html.
Ogni file e' piccolo: titolo, descrizione e testo della scheda (per Google), poi carica la mappa
normale di HOLOMAP gia' sul sistema con la scheda aperta (come un clic). Legge holomap/data/*.json.
Uso: python3 scripts/porte_sistemi.py [id ...]   (senza id: tutti i sistemi esplorabili)"""
import json, os, sys, html, re

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HM = os.path.join(RADICE, 'holomap')
SITO = 'https://cambusadelfalcon.it'
CORE = json.load(open(os.path.join(HM, 'data/core.json')))
CARDS = json.load(open(os.path.join(HM, 'data/cards.json')))['sysCards']
VIEWS = json.load(open(os.path.join(HM, 'data/views.json')))['sysViews']
IMG = json.load(open(os.path.join(HM, 'data/images.json')))
SETT = {s['id']: s['name'] for s in CORE['sectors']}
e = html.escape
SISTEMI = [s for s in CORE['systems'] if s.get('open') and s['id'] in VIEWS]
PER_ID = {s['id']: s for s in SISTEMI}
RISERVATI = set(os.listdir(HM)) | {'en'}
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

def breve(t, n=158):
    t = re.sub(r'\s+', ' ', (t or '').split('\n')[0]).strip()
    return t if len(t) <= n else t[:n][:t[:n].rfind(' ')].rstrip(',;:') + '…'

def foto(s):
    for b in VIEWS[s['id']].get('bodies', []):
        k = (b.get('img') or {}).get('p')
        v = IMG.get(k) if k else None
        if v and os.path.exists(os.path.join(HM, v)): return v
    return None

CARICA = r'''<script>
/* carica la mappa normale di HOLOMAP gia' su questo sistema (la scheda si apre come con un clic) */
(function(){var id=document.documentElement.dataset.sistema;
 if(!location.hash)try{history.replaceState(null,'',location.pathname+location.search+'#'+id+'/ferma')}catch(e){}
 fetch('../index.html').then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){
  var tieni=[].map.call(document.head.querySelectorAll('title,meta[name=description],link[rel=canonical],meta[property^="og:"],meta[name^="twitter:"]'),function(x){return x.outerHTML}).join('');
  h=h.replace(/<title>[\s\S]*?<\/title>/i,'').replace(/<link rel="canonical"[^>]*>/gi,'').replace(/<meta name="description"[^>]*>/gi,'')
     .replace(/<meta property="og:[^"]*"[^>]*>/gi,'').replace(/<meta name="twitter:[^"]*"[^>]*>/gi,'')
     .replace(/<html[^>]*>/i,function(m){return m+'<base href="../">'+tieni});
  document.open();document.write(h);document.close();
 }).catch(function(){location.replace('../#'+id)});
})();
</script>'''

def porta(s):
    sid, nome = s['id'], s['name']
    card = CARDS.get(sid) or {}
    desc = card.get('desc') or VIEWS[sid].get('desc') or ''
    d = dove(s, card)
    meta = breve(desc) or d
    url = f'{SITO}/holomap/{sid}/'
    f = foto(s); og = f'{SITO}/holomap/{f}' if f else f'{SITO}/holomap/anteprima.jpg'
    testo = ''.join(f'<p>{e(x.strip())}</p>' for x in desc.split('\n') if x.strip())
    return f'''<!doctype html>
<html lang="it" data-sistema="{sid}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(nome)} · HOLOMAP, mappa della galassia di Star Wars</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cambusa del Falcon">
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
<div class="carica">Accensione del proiettore…</div>
<article class="porta"><h1>{e(nome)}</h1><p>{e(d)}</p>{testo}<p><a href="../#{sid}">Apri {e(nome)} nella mappa di HOLOMAP</a></p></article>
{CARICA}
</body>
</html>
'''

def main():
    scelti = sys.argv[1:] or [s['id'] for s in SISTEMI]
    for sid in scelti:
        if sid not in PER_ID: sys.exit('non esplorabile o inesistente: ' + sid)
        if sid in RISERVATI and not os.path.exists(os.path.join(HM, sid, '.porta')): sys.exit('nome gia\' usato da una cartella della mappa: ' + sid)
        d = os.path.join(HM, sid); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(porta(PER_ID[sid]))
        open(os.path.join(d, '.porta'), 'w').write('generata da scripts/porte_sistemi.py\n')
    print(f'{len(scelti)} indirizzi scritti su {len(SISTEMI)} sistemi esplorabili')
    if not sys.argv[1:]: aggiorna_sitemap()

def aggiorna_sitemap():
    """rigenera nella sitemap il blocco dei sistemi (tra i due commenti), lasciando il resto com'e'"""
    p = os.path.join(RADICE, 'sitemap.xml'); x = open(p).read()
    A, B = '  <!-- sistemi di HOLOMAP: inizio (scripts/porte_sistemi.py) -->', '  <!-- sistemi di HOLOMAP: fine -->'
    blocco = A + '\n' + ''.join(f'  <url><loc>{SITO}/holomap/{s["id"]}/</loc></url>\n' for s in sorted(SISTEMI, key=lambda s: s['id'])) + B
    if A in x: x = x[:x.index(A)] + blocco + x[x.index(B) + len(B):]
    else: x = x.replace('</urlset>', blocco + '\n</urlset>')
    open(p, 'w').write(x)
    print('sitemap:', x.count('<url>'), 'indirizzi')

if __name__ == '__main__':
    main()
