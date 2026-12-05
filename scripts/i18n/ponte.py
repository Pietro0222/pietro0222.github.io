#!/usr/bin/env python3
"""Ponte fra le correzioni ai dati italiani (scripts/correzioni_dati.py) e la memoria di traduzione.
Quando una frase italiana viene corretta, la sua traduzione gia' rivista resta valida (o va cambiata allo stesso modo):
per ogni frase in memoria che contiene il testo vecchio si aggiunge la frase corretta con la traduzione aggiornata.
Scrive scripts/i18n/memoria/zz_ponte.json. Uso: python3 scripts/i18n/ponte.py"""
import json, os, glob
QUI = os.path.dirname(os.path.abspath(__file__))
# (italiano vecchio, italiano nuovo, inglese vecchio o None = invariato, inglese nuovo)
PONTE = [
    ('dalla pericoloso campo', 'dal pericoloso campo', None, None),
    ('Muro Tempesta eretta', 'Muro Tempesta eretto', None, None),
    ('navigatore Talortai Udi Dis', 'navigatore talortai Udi Dis', None, None),
    ('nel 204ª Ala Caccia', 'nella 204ª Ala Caccia', None, None),
    ('fu inventato la lama di fase', 'fu inventata la lama di fase', None, None),
    ('del 204ª Ala Caccia', 'della 204ª Ala Caccia', None, None),
    ('Unione Tecnologica', 'Tecno Unione', None, None),
    ("situato lungo la Slavers' Chain, che il Givin Drusil Bephorin individuò nei suoi calcoli", "situato lungo la Slavers' Chain; la givin Drusil Bephorin lo individuò nei suoi calcoli", None, None),
    ('62% Zygerrian, 14% Thalassian', '62% Zygerrian, 21% umani, 14% Thalassian', '62% Zygerrian, 14% Thalassian', '62% Zygerrian, 21% Human, 14% Thalassian'),
    ('il pirata ishi tib Pendewqell vi si rifugiò.', 'il pirata ishi tib Pendewqell pensò di rifugiarvisi.', None, None),
    ('colpita nel 232 BBY da un\'Emergenza del Grande Disastro', 'colpita nel 232 BBY da un\'Emersione del Grande Disastro', None, None),
    ('esseri che i nativi credevano divini', 'esseri che i nativi credevano spiriti', 'beings that the natives believed divine', 'beings that the natives believed to be spirits'),
    ('vicino alla Nihil Zona di Occlusione', 'vicino alla Zona di Occlusione dei Nihil', None, None),
    ('il Maestro Jedi Jora Malli andava matto', 'la Maestra Jedi Jora Malli andava matta', None, None),
    ('finì nelle mani della senatrice Yarua', 'finì nelle mani del senatore Yarua', None, None),
    ('; la pagina non vi colloca alcun sistema.', '.', '; the page places no system in it.', '.'),
    ('dove si rifugiarono Lourna Dee e altri Nihil.', 'dove Lourna Dee e alcuni Jedi si recarono in cerca di Muglan Tarantyne.',
     None, 'Tropical jungle planet that Lourna Dee and a number of Jedi visited in search of Muglan Tarantyne.'),
]
mem = {}
for f in sorted(glob.glob(os.path.join(QUI, 'memoria', '*.json'))):
    if f.endswith('zz_ponte.json'): continue
    for x in json.load(open(f)): mem.setdefault(x['it'], x['en'])
out = []
for a, b, ea, eb in PONTE:
    for it, en in mem.items():
        if a in it:
            nit = it.replace(a, b)
            if eb is not None and ea is None: nen = eb           # frase intera nuova
            elif ea is not None: nen = en.replace(ea, eb)   # se il revisore l'ha gia' tolta, resta com'e'
            else: nen = en
            if nen is None: print('ATTENZIONE: traduzione da aggiornare a mano per', nit[:80]); continue
            out.append({'it': nit, 'en': nen})
json.dump(out, open(os.path.join(QUI, 'memoria', 'zz_ponte.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'frasi corrette collegate alla traduzione')
