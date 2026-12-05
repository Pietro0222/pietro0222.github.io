#!/usr/bin/env python3
"""Dati inglesi di HOLOMAP: holomap/data/en/*.json, costruiti dai dati italiani (holomap/data/*.json).
Ogni frase italiana viene sostituita con la sua traduzione dalla memoria di traduzione:
  - glossario/*_en.json  (nomi, luoghi, tipi, etichette, ere, eventi, opere — Fase C)
  - memoria/*.json       (testi delle schede e valori brevi — Fase D)
Le chiavi tecniche (id, colori, immagini, codici) non si toccano mai.
Uso: python3 scripts/i18n/dati_en.py [--rapporto]   -> scrive i file e dice quante frasi mancano."""
import json, os, re, sys, glob, hashlib

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
SRC = os.path.join(RADICE, 'holomap', 'data')
DST = os.path.join(SRC, 'en')
FILES = ['core', 'cards', 'views', 'eras', 'images']
# chiavi che contengono solo codici, percorsi, colori o titoli gia' inglesi: mai tradotte
TECNICHE = {'id', 'sector', 'grid', 'mac', 'sids', 'p', 'atm', 'col', 'look', 'lc', 'm', 'mk', 'nl', 'color', 'reg', 'w', 'u', 'url',
            'src', 'tier', 'source', 'img', 'o', 'mq', 'c', 'pal', 'planets', 'poi', 'bands', 'orb', 'nebula', 'at', 'sys', 'pairWith',
            'pairOf', 'corec', 'glow', 'shield', 'cutd', 'coverPos', 'shape', 'stcol', 'stedge', 'midOf', 'hrCol', 'swCol', 'frCol',
            'phases', 'phase', 'lsids', 'sysOrder', 'cellLabels', 'fonti', 'a', 'bg', 'n_img', 'legendsStops', 'halo', 'core', 'mq'}
# eventi con lo stesso nome italiano ma articoli Wookieepedia diversi: il titolo inglese segue lo slug (campo u)
TITOLO_DA_SLUG = {'Battle_at_Castilon': 'Battle at Castilon', 'Liberation_on_Kashyyyk': 'Liberation on Kashyyyk'}
ITALIANO = re.compile(r"\b(il|lo|la|gli|le|un|una|del|della|dello|dei|delle|degli|di|da|per|con|non|era|erano|fu|nel|nella|sul|sulla|che|e|ed|o|sistema|pianeta|luna|stella|settore|rotta|mondo)\b|[àèéìòù]", re.I)

COLORE = re.compile(r'^#[0-9a-fA-F]{3,8}$')
def tecnica(k, o):
    """valori che non si traducono mai: chiavi tecniche, colori, codici brevi (k: 'n','f','p1'...)"""
    return k in TECNICHE or not o.strip() or bool(COLORE.match(o)) or (k == 'k' and len(o) <= 3) or k in ('firstColumn', 'lastColumn')

def memoria():
    T = {}
    for f in sorted(glob.glob(os.path.join(QUI, 'glossario', '*_en.json'))) + sorted(glob.glob(os.path.join(QUI, 'memoria', '*.json'))):
        for x in json.load(open(f)):
            if x.get('en') is not None and x.get('it') is not None and not x.get('skip'):
                T.setdefault(x['it'], x['en'])
    return T

def traduci(o, T, chiave, stat):
    if isinstance(o, str):
        if tecnica(chiave, o): return o
        if o in T:
            stat['tradotte'] += 1; return T[o]
        if ITALIANO.search(o):
            m = stat['mancanti'].setdefault(o, [0, set()]); m[0] += 1; m[1].add(chiave)
        return o
    if isinstance(o, dict):
        if chiave == 'routeLore':   # schede delle rotte: la chiave è il nome della rotta, che in inglese è tradotto
            return {traduci(k, T, 'name', stat): traduci(v, T, k, stat) for k, v in o.items()}
        if chiave == 'names':   # nomi dei territori delle ere, con chiavi-codice ('c', 'w'...): sono testo
            return {k: traduci(v, T, 'name', stat) for k, v in o.items()}
        r = {k: traduci(v, T, k, stat) for k, v in o.items()}
        if isinstance(o.get('u'), str) and o['u'] in TITOLO_DA_SLUG and 'n' in o: r['n'] = TITOLO_DA_SLUG[o['u']]
        # nome italiano accanto a quello inglese: il codice riconosce il corpo che da' il nome al sistema confrontando
        # l'inizio dei nomi («Felne» / «Sole del sistema Felne»); in inglese «Felne system's sun» lo ingannerebbe
        if isinstance(o.get('name'), str) and r.get('name') != o['name']: r['nit'] = o['name']
        # stessa cosa per la riga «Corpi in orbita»/«Pianeta» e per l'elenco dei corpi (nitv: valore inglese → italiano)
        if isinstance(o.get('info'), dict):
            nv = {}
            for g in ('astro', 'fisiche'):
                for ri, rr in zip(o['info'].get(g) or [], r['info'].get(g) or []):
                    if isinstance(ri, list) and len(ri) >= 2 and ri[0] in ('Corpi in orbita', 'Pianeta') and rr[1] != ri[1]: nv[rr[1]] = ri[1]
            bi, be = o.get('bodies') or [], r.get('bodies') or []
            if bi and len(bi) == len(be):
                ji, je = ', '.join(b.get('name', '') for b in bi), ', '.join(b.get('name', '') for b in be)
                if ji != je: nv[je] = ji
            if nv: r['nitv'] = nv
        return r
    if isinstance(o, list):
        if chiave == 'p' and o and all(isinstance(v, str) and ' ' in v and len(v) > 30 for v in o):   # paragrafi delle schede delle regioni (regLore)
            return [traduci(v, T, 'desc', stat) for v in o]
        if chiave == 'phases' and all(isinstance(v, list) and len(v) == 2 and isinstance(v[1], str) for v in o):   # schede «Prima/Dopo» dei sistemi
            return [[v[0], traduci(v[1], T, 'name', stat)] for v in o]
        return [traduci(v, T, chiave, stat) for v in o]
    return o

def senza_timeline(nome, d):
    """Pietro: la versione inglese non ha collegamenti alla timeline (solo citazioni Wookieepedia).
    Via i link delle battaglie (tl), le Apparizioni e il colore lilla (systems[].ap, tlw) e l'indice delle opere (eras.works)."""
    def via(o):
        if isinstance(o, dict):
            if isinstance(o.get('tl'), list): o.pop('tl')
            for v in o.values(): via(v)
        elif isinstance(o, list):
            for v in o: via(v)
    via(d)
    if nome == 'core':
        d['tlw'] = []
        for s in d.get('systems', []):
            if isinstance(s.get('ap'), list): s.pop('ap')
    if nome == 'eras': d.get('eras', {}).pop('works', None)
    return d

def main():
    T = memoria(); stat = {'tradotte': 0, 'mancanti': {}}
    os.makedirs(DST, exist_ok=True); hashes = {}
    for f in FILES:
        d = json.load(open(os.path.join(SRC, f + '.json')))
        out = d if f == 'images' else traduci(senza_timeline(f, d), T, None, stat)
        testo = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
        open(os.path.join(DST, f + '.json'), 'w').write(testo)
        hashes[f] = hashlib.sha1(testo.encode()).hexdigest()[:10]
    M = stat['mancanti']
    print(f'memoria: {len(T)} frasi · tradotte nei dati: {stat["tradotte"]} · frasi italiane ancora senza traduzione: {len(M)} distinte ({sum(v[0] for v in M.values())} in tutto)')
    json.dump(hashes, open(os.path.join(DST, 'versioni.json'), 'w'))
    if '--rapporto' in sys.argv:
        L = [{'it': k, 'n': v[0], 'chiavi': sorted(map(str, v[1]))} for k, v in sorted(M.items(), key=lambda x: -x[1][0])]
        json.dump(L, open(os.path.join(QUI, 'mancanti.json'), 'w'), ensure_ascii=False, indent=0)
        print('elenco in scripts/i18n/mancanti.json')

if __name__ == '__main__':
    main()
