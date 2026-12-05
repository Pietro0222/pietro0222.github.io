#!/usr/bin/env python3
"""Fase D: applica la revisione a un pacchetto e lo mette nella memoria di traduzione.
lotti/<nome>_en.json + lotti/<nome>_rev.json (proposte del revisore) -> memoria/<nome>.json ({it, en}).
Si applicano tutte le proposte, tranne gli id passati con --salta (proposte respinte dal coordinatore).
Uso: python3 approva.py <nome> [--salta id1,id2]"""
import json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
MEM = os.path.join(os.path.dirname(QUI), 'memoria')

nome = sys.argv[1]
salta = set(sys.argv[sys.argv.index('--salta') + 1].split(',')) if '--salta' in sys.argv else set()
I = json.load(open(os.path.join(QUI, 'lotti', nome + '.json')))
O = json.load(open(os.path.join(QUI, 'lotti', nome + '_en.json')))
assert [x['id'] for x in I] == [x['id'] for x in O] and [x['it'] for x in I] == [x['it'] for x in O], 'pacchetto non allineato'
pr = os.path.join(QUI, 'lotti', nome + '_rev.json')
R = {}
for f in (pr, pr.replace('_rev.json', '_rev_extra.json')):   # _rev_extra: correzioni trovate rivedendo un altro pacchetto
    if os.path.exists(f): R.update({r['id']: r for r in json.load(open(f))})
fatte = 0
for x in O:
    r = R.get(x['id'])
    if r and x['id'] not in salta and r.get('en_proposta'):
        x['en'] = r['en_proposta']; fatte += 1
os.makedirs(MEM, exist_ok=True)
json.dump([{'it': x['it'], 'en': x['en']} for x in O], open(os.path.join(MEM, nome + '.json'), 'w'), ensure_ascii=False, indent=0)
print(f'{nome}: {len(O)} frasi in memoria, {fatte} correzioni del revisore applicate, {len(salta & set(R))} respinte')
