#!/usr/bin/env python3
"""Fase D, passata finale di coerenza su tutta la memoria di traduzione (scripts/i18n/memoria/*.json).
Applica le regole comuni decise durante le revisioni dove qualche pacchetto le aveva mancate.
Si puo' rilanciare: le sostituzioni non trovano piu' nulla da cambiare. Uso: python3 uniforma.py"""
import json, os, glob, re
QUI = os.path.dirname(os.path.abspath(__file__))
MEM = os.path.join(os.path.dirname(QUI), 'memoria')

REGOLE = [
    # (nome, espressione, sostituzione, condizione sulla frase)
    ('era minuscola', r'\b(Imperial|Republic|High Republic|New Republic) Era\b(?!\))', r'\1 era', None),
    ('X Space senza articolo', r'\bthe (Bothan|Hutt|Chiss|Tagge) Space\b', r'\1 Space', None),
    ('% Other', r'(\d% )other\b', r'\1Other', None),
    ('High Republic era', r'\bDuring the High Republic\b(?! era)', 'During the High Republic era', None),
    ('Skangravi-Mestun (titolo Wookieepedia)', r'Skangravi–Mestun Regional Hyperlane', 'Skangravi-Mestun Regional Hyperlane', None),
    ('Viper probe droid', r'\bviper probe droid', 'Viper probe droid', None),
    ('niente "hyperspace route" dopo Run/Route', r'\b(Run|Route) hyperspace route\b', r'\1', None),
    ('niente "the moon X Moon"', r'\bthe moon (\w+) Moon\b', r'\1 Moon', None),
    ('human minuscolo nel testo', r'(?<![.:!?]\s)(?<!^)\bHuman(s?)\b(?!,| \(|\d| and Zabrak)', r'human\1', lambda e: len(e) > 60 and '%' not in e),
    ('Galactic Centre (articolo canon)', r'\bGalactic Center\b', 'Galactic Centre', None),
    ('toward', r'\btowards\b', 'toward', None),
    ('catalogued (come «Uncatalogued» in tutta la mappa)', r'\bcataloged\b', 'catalogued', None),
]

def main():
    tot = {}
    for f in sorted(glob.glob(os.path.join(MEM, '*.json'))):
        D = json.load(open(f)); cambiato = False
        for x in D:
            e = x['en']
            for nome, rx, sost, cond in REGOLE:
                if cond and not cond(e): continue
                e2, n = re.subn(rx, sost, e)
                if n: tot[nome] = tot.get(nome, 0) + n; e = e2
            if e != x['en']: x['en'] = e; cambiato = True
        if cambiato: json.dump(D, open(f, 'w'), ensure_ascii=False, indent=0)
    for k, v in tot.items(): print(f'{k}: {v}')
    print('nessuna modifica' if not tot else 'fatto')

if __name__ == '__main__':
    main()
