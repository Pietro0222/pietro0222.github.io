#!/usr/bin/env python3
"""Fase D: controlli globali sui dati inglesi (dopo dati_en.py).
1. Ogni espressione regolare del codice italiano che legge i dati deve dare lo stesso risultato
   sul valore italiano e sulla sua traduzione (con l'espressione inglese di genera_en.py).
2. Nessuna collisione: due nomi italiani diversi non devono diventare lo stesso nome inglese
   (il codice collega rotte, scali e corpi per nome).
Uso: python3 verifica.py"""
import json, os, re, sys, collections
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(QUI))
import dati_en as DE

T = DE.memoria()
# (regex italiana, regex inglese, chiavi dei dati a cui si applica)
PAIA = [
    (r'non catalogat', r'uncatalogued', re.I, ('name',)),
    (r'minore', r'minor planet', re.I, ('kind',)),
    (r'stazion', r'station', re.I, ('kind',)),
    (r'relitt', r'wreck', re.I, ('kind',)),
    (r'^lune\b', r'^(uncatalogued )?moons\b', re.I, ('name',)),
    (r'\b(due|tre|quattro|cinque|sei|sette|otto)\s+lune\b', r'\b(two|three|four|five|six|seven|eight)\s+(?:[a-z-]+\s+)?moons\b', 0, ('desc_lune',)),
    (r'^Oggetto', r'^(Unspecified )?[Aa]stronomical object', 0, ('kind',)),
    (r'^Lun', r'^Moon', 0, ('kind',)),
    (r'^(Pianeta|Oggetto)', r'^(Planet|Minor planet|(Unspecified )?[Aa]stronomical object)\b', 0, ('kind',)),
    (r'^Sistema', r'^(System|Binary black hole system)', 0, ('kind',)),
    (r'\(?aspetto stimato\)?', r'\(?estimated appearance\)?', re.I, ('desc',)),
    (r'occupat|membro|Consiglio|affiliat|base |mondo d', None, re.I, ('cwl', 'gcl', 'nrl')),
]
NOMI = ('name', 'stops', 'lstops', 'title', 'n', 'routes', 'aboveOf', 'sharedPairs', 'sharedFirst', 'sub')

valori = collections.defaultdict(set)
def w(o, k):
    if isinstance(o, str): valori[k].add(o)
    elif isinstance(o, dict):
        # il conteggio delle lune dalla descrizione vale solo per i gruppi di lune («Lune di X»)
        if isinstance(o.get('name'), str) and re.match(r'(?i)^lune\b', o['name']) and isinstance(o.get('desc'), str):
            valori['desc_lune'].add(o['desc'])
        for kk, v in o.items(): w(v, kk)
    elif isinstance(o, list):
        for v in o: w(v, k)
for f in ('core', 'cards', 'views', 'eras'):
    w(json.load(open(os.path.join(DE.SRC, f + '.json'))), None)

problemi = []
for ri, re_en, fl, chiavi in PAIA:
    a = re.compile(ri, fl)
    for k in chiavi:
        for v in valori[k]:
            if v not in T: continue
            if re_en is None:   # solo segnalazione: la frase inglese equivalente va scelta a mano
                continue
            if bool(a.search(v)) != bool(re.compile(re_en, fl).search(T[v])):
                problemi.append(f'/{ri}/ su {k}: «{v[:70]}» -> «{T[v][:70]}»')

# appartenenza territoriale: l'espressione inglese si ricava dalle traduzioni, qui si controlla solo che esista
ITA = re.compile(PAIA[-1][0], re.I)
righe = [(v, T[v]) for k in ('cwl', 'gcl', 'nrl') for v in valori[k] if v in T]
EN_TERR = re.compile(r'occupied|occupation|member|Council|affiliat|aligned|\bbase\b|homeworld|\bworld\b', re.I)
for v, e in righe:
    if bool(ITA.search(v)) != bool(EN_TERR.search(e)):
        problemi.append(f'appartenenza: «{v[:70]}» ({bool(ITA.search(v))}) -> «{e[:70]}»')

inv = collections.defaultdict(set)
for k in NOMI:
    for v in valori[k]:
        inv[T.get(v, v)].add(v)
for en, its in inv.items():
    STESSO = {'Socorro asteroid belts', 'Norisyn sun'}   # stesso oggetto con due nomi italiani
    if len(its) > 1 and en not in STESSO and not (len(its) == 2 and en in its): problemi.append(f'collisione: {sorted(its)} -> «{en}»')

print('\n'.join(problemi) if problemi else 'nessun problema')
print(len(problemi), 'problemi')
