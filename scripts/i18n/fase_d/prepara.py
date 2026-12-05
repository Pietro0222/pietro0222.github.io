#!/usr/bin/env python3
"""Fase D: prepara i pacchetti di frasi da tradurre (scripts/i18n/fase_d/lotti/).
Raccoglie ogni frase dei dati italiani che non ha ancora traduzione nella memoria, con il contesto
(chiave del dato, etichetta della riga, sistema). Uso: python3 prepara.py corte|lunghe [frasi_per_pacchetto]"""
import json, os, sys, collections
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(QUI))
import dati_en as DE

def raccogli():
    T = DE.memoria()
    V = collections.OrderedDict()
    def w(o, k, etichetta, dove, file):
        if isinstance(o, str):
            if DE.tecnica(k, o) or o in T: return
            x = V.setdefault(o, {'it': o, 'n': 0, 'chiavi': set(), 'etichette': set(), 'dove': set(), 'file': file})
            x['n'] += 1; x['chiavi'].add(str(k))
            if etichetta: x['etichette'].add(etichetta)
            if dove and len(x['dove']) < 3: x['dove'].add(dove)
        elif isinstance(o, dict) and k == 'names':
            for kk, v in o.items(): w(v, 'name', None, dove, file)
        elif isinstance(o, dict):
            d = o.get('id') if isinstance(o.get('id'), str) else dove
            for kk, v in o.items(): w(v, kk, None, d, file)
        elif isinstance(o, list) and k == 'p' and o and all(isinstance(v, str) and ' ' in v and len(v) > 30 for v in o):
            for v in o: w(v, 'desc', None, dove, file)
        elif isinstance(o, list) and k == 'phases' and all(isinstance(v, list) and len(v) == 2 and isinstance(v[1], str) for v in o):
            for v in o: w(v[1], 'name', None, dove, file)
        elif isinstance(o, list):
            if len(o) == 2 and all(isinstance(v, str) for v in o) and k in ('astro', 'fisiche', 'sociali', 'facts', 'f'):
                w(o[0], k, None, dove, file); w(o[1], k, o[0], dove, file)   # riga [etichetta, valore]
            else:
                for v in o: w(v, k, etichetta, dove, file)
    for f in ['eras', 'core', 'cards', 'views']:
        d = DE.senza_timeline(f, json.load(open(os.path.join(DE.SRC, f + '.json'))))
        if f in ('cards', 'views'):   # cards.json = {sysCards:{id:...}, routeLore:{id:...}}, views.json = {sysViews:{id:...}}
            for gruppo, dd in d.items():
                if isinstance(dd, dict):
                    for sid, v in dd.items(): w(v, sid, None, sid, f)
                else: w(dd, gruppo, None, None, f)
        else: w(d, None, None, None, f)
    out = []
    for x in V.values():
        x['chiavi'] = sorted(x['chiavi']); x['etichette'] = sorted(x['etichette'])[:3]; x['dove'] = sorted(x['dove'])
        out.append(x)
    return out

if __name__ == '__main__':
    tipo = sys.argv[1]; assert tipo in ('corte', 'lunghe'), 'uso: prepara.py corte|lunghe [dimensione]'
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 3500
    L = [x for x in raccogli() if (len(x['it']) <= 60) == (tipo == 'corte')]
    os.makedirs(os.path.join(QUI, 'lotti'), exist_ok=True)
    if tipo == 'lunghe':   # pacchetti di circa `per` caratteri, nell'ordine: ere, rotte, schede dei sistemi, resto
        n, cur, tot, k = 0, [], 0, 0
        for j, x in enumerate(L):
            cur.append(dict(id=f'l{j:05d}', **x)); tot += len(x['it'])
            if tot >= per or j == len(L) - 1:
                n += 1; json.dump(cur, open(os.path.join(QUI, 'lotti', f'lunghe_{n:02d}.json'), 'w'), ensure_ascii=False, indent=0)
                cur, tot = [], 0
        print('lunghe', len(L), 'frasi in', n, 'pacchetti'); sys.exit()
    for i in range(0, len(L), per):
        p = [dict(id=f'{tipo[0]}{i + j:05d}', **x) for j, x in enumerate(L[i:i + per])]
        json.dump(p, open(os.path.join(QUI, 'lotti', f'{tipo}_{i // per + 1:02d}.json'), 'w'), ensure_ascii=False, indent=0)
    print(tipo, len(L), 'frasi in', (len(L) + per - 1) // per, 'pacchetti')
