#!/usr/bin/env python3
"""Genera le pagine «dov'è» dei sistemi esplorabili di HOLOMAP: holomap/sistemi/<id>/index.html.
Legge solo holomap/data/*.json (gli stessi dati della mappa). Uso:
  python3 scripts/pagine_sistemi.py            -> tutti i sistemi esplorabili
  python3 scripts/pagine_sistemi.py scarif ... -> solo quelli indicati
"""
import json, os, sys, html, math, re, urllib.parse

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HM = os.path.join(RADICE, 'holomap')
SITO = 'https://cambusadelfalcon.it'
CORE = json.load(open(os.path.join(HM, 'data/core.json')))
CARDS = json.load(open(os.path.join(HM, 'data/cards.json')))['sysCards']
VIEWS = json.load(open(os.path.join(HM, 'data/views.json')))['sysViews']
IMG = json.load(open(os.path.join(HM, 'data/images.json')))
TLW = CORE.get('tlw') or []
SETT = {s['id']: s['name'] for s in CORE['sectors']}
REG_LAB = {r['id']: r for r in CORE['regionLabels']}
ERE = [('hrl', 'Alta Repubblica'), ('cwl', 'Guerre dei Cloni'), ('gcl', 'Guerra Civile Galattica'), ('nrl', 'Nuova Repubblica')]
TL = SITO + '/timeline/cronologia-star-wars.html'
e = html.escape

SISTEMI = [s for s in CORE['systems'] if s.get('open') and s['id'] in VIEWS]
PER_ID = {s['id']: s for s in SISTEMI}

def img(chiave):
    """percorso servito (relativo a /holomap/) di un'immagine dei dati, o None"""
    if not chiave: return None
    v = IMG.get(chiave)
    if v and os.path.exists(os.path.join(HM, v)): return v
    if os.path.exists(os.path.join(HM, chiave)): return chiave
    return None

def info_val(info, etichetta):
    for gruppo in (info or {}).values():
        for k, v in gruppo:
            if k.lower() == etichetta.lower(): return v
    return None

def regione(s, card):
    r = info_val((card or {}).get('info'), 'Regione')
    if r: return r
    for k in ('deep', 'core', 'col', 'inn', 'exp', 'mid', 'outer', 'wild', 'unk', 'hutt'):
        if s.get(k) is True and k in REG_LAB: return REG_LAB[k]['name']
    return None

PREP = {'Nucleo Profondo': 'nel', 'Mondi del Nucleo': 'nei', 'Colonie': 'nelle', 'Orlo Interno': "nell'", 'Regione di Espansione': 'nella',
        'Orlo Intermedio': "nell'", 'Orlo Esterno': "nell'", 'Spazio Selvaggio': 'nello', 'Regioni Ignote': 'nelle', 'Spazio Hutt': 'nello'}
def nella(reg):
    p = PREP.get(reg)
    if not p: return f'nella regione {reg}'
    return p + reg if p.endswith("'") else f'{p} {reg}'

def paragrafi(testo, aperti=None):
    """come testo_html, ma oltre i primi `aperti` paragrafi il resto va in «Continua a leggere»"""
    h = testo_html(testo)
    if aperti is None: return h
    parti = h.split('\n'); n = 0; taglio = None
    for i, x in enumerate(parti):
        if x.startswith('<p>'):
            n += 1
            if n == aperti: taglio = i + 1; break
    if taglio is None or taglio >= len(parti): return h
    return '\n'.join(parti[:taglio]) + '<details><summary>Continua a leggere</summary>' + '\n'.join(parti[taglio:]) + '</details>'

def testo_html(testo):
    """testo dei dati -> html: righe brevi senza punto finale diventano sottotitoli"""
    out = []
    for blocco in re.split(r'\n+', (testo or '').strip()):
        b = blocco.strip()
        if not b: continue
        if len(b) < 40 and not re.search(r'[.!?…:;]$', b):
            out.append(f'<h4>{e(b)}</h4>')
        else:
            out.append(f'<p>{e(b)}</p>')
    return '\n'.join(out)

def prima_frase(testo, n=158):
    t = re.sub(r'\s+', ' ', (testo or '').split('\n')[0]).strip()
    if len(t) <= n: return t
    t = t[:n]
    return t[:t.rfind(' ')].rstrip(',;:') + '…'

def tabella(info):
    righe = []
    for gruppo in ('astro', 'fisiche', 'sociali'):
        for k, v in (info or {}).get(gruppo, []):
            righe.append(f'<tr><th>{e(k)}</th><td>{e(str(v))}</td></tr>')
    return f'<table class="dati">{"".join(righe)}</table>' if righe else ''

# ---------- mini-mappa: regioni della galassia e punto del sistema ----------
def anelli(geo):
    """porta qualsiasi annidamento di poligoni a una lista di anelli [[x,y],...]"""
    if not geo: return []
    if isinstance(geo[0], (int, float)): return []
    if isinstance(geo[0], list) and geo[0] and isinstance(geo[0][0], (int, float)): return [geo]
    out = []
    for g in geo: out += anelli(g)
    return out

def percorso(geo):
    return ''.join('M' + 'L'.join(f'{x:.0f},{y:.0f}' for x, y in a) + 'Z' for a in anelli(geo) if len(a) > 2)

ORDINE_REG = [('unk', 'unkRegion', None), ('wild', 'wildRegion', None), ('outer', 'outerRegion', 'outerHole'),
              ('hutt', 'huttRegion', None), ('mid', 'midRegion', 'midHole'), ('exp', 'expRegion', None),
              ('inn', 'innRegion', None), ('col', 'colRegion', None), ('core', 'coreRegion', None)]

def limiti():
    """riquadro quadrato attorno a tutte le regioni, con un margine"""
    P = [pt for _, k, _b in ORDINE_REG for a in anelli(CORE.get(k)) for pt in a]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    m = 30; w = max(max(xs) - min(xs), max(ys) - min(ys)) + 2 * m
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2

def galassia_svg():
    """regioni della galassia, una volta sola per tutte le pagine (holomap/sistemi/galassia.svg)"""
    x0, y0, x1, y1 = limiti()
    p = []
    for rid, chiave, buco in ORDINE_REG:
        d = percorso(CORE.get(chiave)) + (percorso(CORE.get(buco)) if buco else '')
        if d:
            col = REG_LAB.get(rid, {}).get('color', '#8aa')
            p.append(f'<path d="{d}" fill="{col}" fill-opacity=".13" stroke="{col}" stroke-opacity=".55" stroke-width="2" fill-rule="evenodd"/>')
    cx, cy = CORE['center']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}">'
            + ''.join(p) + f'<circle cx="{cx}" cy="{cy}" r="9" fill="#fff" fill-opacity=".8"/></svg>')

def minimappa(s):
    x0, y0, x1, y1 = limiti()
    vb = f'{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}'
    return (f'<div class="mm"><img src="../galassia.svg" alt="" width="360" height="360">'
            f'<svg viewBox="{vb}" role="img" aria-label="Posizione di {e(s["name"])} nella galassia">'
            f'<circle cx="{s["x"]}" cy="{s["y"]}" r="34" fill="none" stroke="#ffe08a" stroke-width="5"/>'
            f'<circle cx="{s["x"]}" cy="{s["y"]}" r="11" fill="#ffe08a"/></svg></div>')

def vicini(s, n=6):
    d = sorted((math.hypot(o['x'] - s['x'], o['y'] - s['y']), o) for o in SISTEMI if o['id'] != s['id'])
    return [o for _, o in d[:n]]

def corpo_html(b, sid):
    foto = img((b.get('img') or {}).get('p'))
    figura = f'<img src="../../{e(foto)}" alt="{e(b["name"])}" loading="lazy" width="320" height="320">' if foto else ''
    lune = b.get('moons') or []
    lune_html = ''
    if lune:
        lune_html = '<div class="lune"><h4>Lune</h4>' + ''.join(
            f'<div class="luna"><b>{e(m["name"])}</b>{paragrafi(m.get("desc"))}</div>' for m in lune) + '</div>'
    return (f'<article class="corpo" id="{e(b["id"])}"><div class="ct">{figura}<div><p class="tipo">{e(b.get("kind") or "")}</p>'
            f'<h3>{e(b["name"])}</h3>{tabella(b.get("info"))}</div></div>{paragrafi(b.get("desc"), 2)}{lune_html}</article>')

def pagina(s):
    sid, nome = s['id'], s['name']
    card, view = CARDS.get(sid) or {}, VIEWS[sid]
    reg, sett = regione(s, card), SETT.get(s.get('sector')) or info_val(card.get('info'), 'Settore')
    rotte = info_val(card.get('info'), 'Rotte')
    corpi = [b for b in view.get('bodies', []) if not str(b.get('minor')) in ('1', 'True')] or view.get('bodies', [])
    foto0 = next((img((b.get('img') or {}).get('p')) for b in corpi if img((b.get('img') or {}).get('p'))), None)
    # dove si trova, in una frase
    pezzi = []
    if reg: pezzi.append(nella(reg))
    if sett: pezzi.append(f'nel settore {sett}')
    if s.get('grid'): pezzi.append(f'nel quadrante {s["grid"]} della Griglia Galattica Standard')
    dove = (f'{nome} si trova ' + ', '.join(pezzi) + '.' if pezzi else '') + (f' Rotte iperspaziali: {rotte}.' if rotte else '')
    desc = card.get('desc') or view.get('desc') or ''
    meta = prima_frase(desc) or dove
    titolo = f"{nome}: dov'è, pianeti e storia del sistema · HOLOMAP"
    url = f'{SITO}/holomap/sistemi/{sid}/'
    ere = ''.join(f'<li><b>{lab}</b> {e(s[k])}</li>' for k, lab in ERE if s.get(k))
    opere = [TLW[i] for i in (s.get('ap') or []) if 0 <= i < len(TLW)]
    opere_html = ''.join(f'<li><a href="{TL}#opera-{urllib.parse.quote(oid)}">{e(t)}</a></li>' for oid, t in opere)
    fonti = card.get('fonti') or view.get('fonti') or []
    fonti_html = ', '.join(f'<a href="https://starwars.fandom.com/wiki/{urllib.parse.quote(f.replace(" ", "_"))}" rel="noopener">{e(f)}</a>' for f in fonti)
    vic = ''.join(f'<li><a href="../{o["id"]}/">{e(o["name"])}</a></li>' for o in vicini(s))
    briciole = [('HOLOMAP', '../../')] + ([(reg, None)] if reg else []) + ([(f'Settore {sett}', None)] if sett else []) + [(nome, None)]
    bc_html = ' <span>›</span> '.join(f'<a href="{u}">{e(t)}</a>' if u else f'<span>{e(t)}</span>' for t, u in briciole)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "HOLOMAP", "item": SITO + '/holomap/'},
        {"@type": "ListItem", "position": 2, "name": nome, "item": url}]}
    og = f'{SITO}/holomap/{foto0}' if foto0 else f'{SITO}/holomap/anteprima.jpg'
    return f'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titolo)}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Cambusa del Falcon">
<meta property="og:title" content="{e(nome)} · HOLOMAP">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/icone/icona-180-tonda.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oxanium:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../stile.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="testa"><a class="logo" href="../../"><span class="ring"></span>HOLOMAP</a><a class="casa" href="/">La Cambusa del Falcon</a></header>
<main>
<nav class="briciole" aria-label="Percorso">{bc_html}</nav>
<section class="apertura">
<div><p class="tipo">{e(s.get("kind") or "Sistema")}{" esplorabile" if (s.get("kind") or "Sistema") == "Sistema" else ""}</p>
<h1>{e(nome)}</h1>
<p class="dove">{e(dove)}</p>
<div class="azioni"><a class="bt primo" href="../../#{sid}">Apri {e(nome)} nella mappa</a><a class="bt" href="../../#{sid}/entra">Entra nel sistema</a></div></div>
<figure class="posizione">{minimappa(s)}<figcaption>Posizione di {e(nome)} nella galassia</figcaption></figure>
</section>
<section class="blocco"><h2>Il sistema</h2>{paragrafi(desc)}{tabella(card.get("info"))}</section>
{f'<section class="blocco"><h2>Nelle ere della galassia</h2><ul class="ere">{ere}</ul></section>' if ere else ''}
<section class="blocco"><h2>{"Pianeti e corpi del sistema" if len(corpi) != 1 else "Il pianeta"}</h2>{''.join(corpo_html(b, sid) for b in corpi)}</section>
{f'<section class="blocco"><h2>Dove compare</h2><p>Film, serie, libri, fumetti e giochi in cui compare {e(nome)}, nella timeline della Cambusa:</p><ul class="opere">{opere_html}</ul></section>' if opere_html else ''}
<section class="blocco"><h2>Sistemi vicini</h2><ul class="vicini">{vic}</ul></section>
</main>
<footer class="piede">
{f'<p>Fonti: {fonti_html} (Wookieepedia).</p>' if fonti_html else ''}
<p>HOLOMAP è un progetto amatoriale e senza scopo di lucro della Cambusa del Falcon, non affiliato né approvato da Lucasfilm Ltd. o The Walt Disney Company. Star Wars e i relativi personaggi, luoghi, marchi e immagini ufficiali appartengono ai rispettivi titolari dei diritti. Le immagini di pianeti e sistemi sono generate con l'intelligenza artificiale. Testi da <a href="https://starwars.fandom.com/" rel="noopener">Wookieepedia</a>, tradotti e adattati, con licenza <a href="https://creativecommons.org/licenses/by-sa/3.0/deed.it" rel="noopener">CC BY-SA 3.0</a>. Per segnalazioni o rimozioni <a href="mailto:starwarsita.redazione@gmail.com">scrivici</a>.</p>
</footer>
</body>
</html>
'''

def main():
    os.makedirs(os.path.join(HM, 'sistemi'), exist_ok=True)
    scelti = sys.argv[1:] or [s['id'] for s in SISTEMI]
    mancanti = [x for x in scelti if x not in PER_ID]
    if mancanti: sys.exit('sistemi non esplorabili o inesistenti: ' + ', '.join(mancanti))
    open(os.path.join(HM, 'sistemi', 'galassia.svg'), 'w').write(galassia_svg())
    for sid in scelti:
        d = os.path.join(HM, 'sistemi', sid); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(pagina(PER_ID[sid]))
    print(f'{len(scelti)} pagine scritte su {len(SISTEMI)} sistemi esplorabili')

if __name__ == '__main__':
    main()
