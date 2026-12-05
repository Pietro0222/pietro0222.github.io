#!/usr/bin/env python3
"""Correzioni ai dati italiani di HOLOMAP trovate durante la traduzione (revisori della Fase C/D).
Si rilancia dopo ogni estrazione dei dati da MAPPA (procedura, passo 3): ogni correzione si applica
solo se trova ancora il testo sbagliato, quindi lanciarla due volte non cambia nulla.
Alla fine aggiorna le versioni dei file dati in holomap/index.html (const F).
Uso: python3 scripts/correzioni_dati.py"""
import json, os, re, hashlib

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(RADICE, 'holomap', 'data')
PAGINA = os.path.join(RADICE, 'holomap', 'index.html')


def carica(n):
    return json.load(open(os.path.join(DATI, n + '.json')))


def salva(n, d):
    t = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(DATI, n + '.json'), 'w').write(t)


def cammina(o, f):
    """applica f a ogni dizionario"""
    if isinstance(o, dict):
        f(o)
        for v in o.values(): cammina(v, f)
    elif isinstance(o, list):
        for v in o: cammina(v, f)


fatte = []

# 1. Atterra: la stessa cintura compariva con due nomi; si usa quello della scheda («Cintura di Atterra», Atterra Belt)
views = carica('views')
def atterra(o):
    if o.get('name') == 'Fascia di asteroidi di Atterra':
        o['name'] = 'Cintura di Atterra'; fatte.append('Atterra: «Fascia di asteroidi di Atterra» -> «Cintura di Atterra»')
cammina(views, atterra)

# 2. Kashyyyk: «Via della Notte» e «Nightroad» sono la stessa rotta; resta solo il nome italiano
def nightroad(o):
    for k in ('astro',):
        for riga in o.get(k) or []:
            if isinstance(riga, list) and len(riga) == 2 and riga[0] == 'Rotte' and 'Via della Notte' in riga[1] and ', Nightroad' in riga[1]:
                riga[1] = riga[1].replace(', Nightroad', ''); fatte.append('Kashyyyk: rotta Nightroad doppia')
cammina(views, nightroad)
salva('views', views)

# 3. «Terza battaglia di Geonosis»: viene da Disney Infinity 3.0, non canonica su Wookieepedia -> tolta
eras = carica('eras')
def geonosis(o):
    if isinstance(o.get('b'), list):
        prima = len(o['b'])
        o['b'] = [b for b in o['b'] if not (isinstance(b, dict) and b.get('u') == 'Third_Battle_of_Geonosis')]
        if len(o['b']) < prima: fatte.append('Geonosis: tolta la Terza battaglia (non canonica)')
cammina(eras, geonosis)
salva('eras', eras)

# versioni dei file dati nella pagina
p = open(PAGINA).read()
for n in ('core', 'cards', 'views', 'eras', 'images'):
    h = hashlib.sha1(open(os.path.join(DATI, n + '.json'), 'rb').read()).hexdigest()[:10]
    p = re.sub(r'\["' + n + r'","[0-9a-f]{10}"\]', f'["{n}","{h}"]', p, count=1)
open(PAGINA, 'w').write(p)
print('\n'.join(fatte) if fatte else 'nessuna correzione da fare (gia\' applicate)')
