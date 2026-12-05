#!/usr/bin/env python3
"""Controlli automatici di un pacchetto tradotto della Fase D.
Uso: python3 controlla.py <nome-pacchetto>   (es. corte_01) -> elenco dei problemi, codice 1 se ce ne sono."""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__))

STOP = re.compile(r"(?<!['’])\b(il|lo|gli|della|dello|delle|degli|dei|nel|nella|nelle|negli|sul|sulla|sulle|dal|dalla|dalle|alla|alle|agli|"
                  r"che|non|erano|fu|furono|sono|anche|questo|questa|quale|quando|ma|però|poi|ancora|tra|fra|verso|dopo|prima|"
                  r"sistema|pianeta|pianeti|luna|lune|stella|settore|rotta|mondo|mondi|anni|guerra|battaglia|una|uno|per|con)\b(?!['’])", re.I)
GLOSSARIO = {}
for riga in open(os.path.join(QUI, 'glossario.tsv')):
    if '\t' in riga:
        a, b = riga.rstrip('\n').split('\t', 1); GLOSSARIO[a] = b
NOMI_ITALIANI_AMMESSI = {'Del Zennis', 'Nuon e Safyd', 'Va di Gult'}

def numeri(t, it):
    """numeri normalizzati: 12.765 (it) -> 12765 ; 1,5 (it) -> 1.5 ; 12,765 (en) -> 12765"""
    t = re.sub(r'(?<=\d)[ \u00a0\u202f](?=\d{3}\b)', '', t)
    t = re.sub(r'(?<=\d)[.](?=\d{3}\b)', '', t) if it else re.sub(r'(?<=\d),(?=\d{3}\b)', '', t)
    if it: t = re.sub(r'(?<=\d),(?=\d)', '.', t)
    return sorted(re.findall(r'\d+(?:\.\d+)?', t))

def controlla(nome):
    I = json.load(open(os.path.join(QUI, 'lotti', nome + '.json')))
    O = json.load(open(os.path.join(QUI, 'lotti', nome + '_en.json')))
    P = []
    if len(I) != len(O): P.append(f'numero di voci diverso: {len(I)} in ingresso, {len(O)} in uscita')
    for a, b in zip(I, O):
        i = a['id']
        if b.get('id') != i or b.get('it') != a['it']: P.append(f'{i}: id o testo italiano non corrispondono (ordine sbagliato?)'); continue
        en = b.get('en')
        if not isinstance(en, str) or not en.strip(): P.append(f'{i}: traduzione vuota'); continue
        it = a['it']
        if numeri(it, True) != numeri(en, False): P.append(f'{i}: numeri diversi {numeri(it, True)} -> {numeri(en, False)} | {en[:80]}')
        for s in ('BBY', 'ABY'):
            if it.count(s) != en.count(s): P.append(f'{i}: {s} {it.count(s)} -> {en.count(s)}')
        if it.count('\n') != en.count('\n'): P.append(f'{i}: a capo {it.count(chr(10))} -> {en.count(chr(10))}')
        if en == it and re.match(r'^(img|i|neb)/', it): continue
        m = STOP.search(en) if en != it else re.compile(STOP.pattern).search(en)   # nome lasciato uguale: solo parole minuscole
        if m and not any(n in en for n in NOMI_ITALIANI_AMMESSI): P.append(f'{i}: italiano rimasto? «{m.group(0)}» in: {en[:100]}')
        if it in GLOSSARIO and en != GLOSSARIO[it]: P.append(f'{i}: il glossario dice «{GLOSSARIO[it]}», tradotto «{en}»')
        if '«' in en or '»' in en: P.append(f'{i}: virgolette italiane «»')
        if len(it) > 80 and not (0.6 < len(en) / len(it) < 1.5): P.append(f'{i}: lunghezza sospetta {len(it)} -> {len(en)} caratteri')
    return P

if __name__ == '__main__':
    P = controlla(sys.argv[1])
    print('\n'.join(P[:300]) if P else 'nessun problema')
    if len(P) > 300: print(f'... e altri {len(P) - 300}')
    print(f'{len(P)} problemi')
    sys.exit(1 if P else 0)
