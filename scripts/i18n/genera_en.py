#!/usr/bin/env python3
"""Genera la versione inglese di HOLOMAP (en/holomap/index.html) dalla mappa italiana (holomap/index.html).
Non modifica la versione italiana. Traduzioni dell'interfaccia: scripts/i18n/ui_en.json (it -> en).
Uso: python3 scripts/i18n/genera_en.py   (richiede node con acorn e acorn-walk: npm i acorn acorn-walk in scripts/i18n)"""
import json, os, re, subprocess, sys, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dati_en as DE

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
SRC = os.path.join(RADICE, 'holomap', 'index.html')
DST = os.path.join(RADICE, 'en', 'holomap', 'index.html')
SITO = 'https://cambusadelfalcon.it'
ATTR = re.compile(r'\b(aria-label|title|placeholder|alt)=(["\'])(.*?)\2')

def dizionario():
    D = {}
    for x in json.load(open(os.path.join(QUI, 'ui_en.json'))):
        if not x.get('skip') and x.get('en') is not None: D[x['it']] = x['en']
    return D

def traduci_pezzo(t, D, usati):
    k = t.strip()
    if k in D:
        usati.add(k)
        i = t.index(k)
        return t[:i] + D[k] + t[i + len(k):]
    return t

def traduci_valore(v, D, usati):
    """traduce le parti visibili di una stringa del codice: testo fra i tag e attributi aria-label/title/placeholder/alt"""
    out = []
    for tok in re.split(r'(<[^>]*>)', v):
        if tok.startswith('<'):
            out.append(ATTR.sub(lambda m: f'{m.group(1)}={m.group(2)}{traduci_pezzo(m.group(3), D, usati)}{m.group(2)}', tok))
        else:
            # pezzi di tag spezzati fra due stringhe: '" title="Apri '
            tok2 = ATTR.sub(lambda m: f'{m.group(1)}={m.group(2)}{traduci_pezzo(m.group(3), D, usati)}{m.group(2)}', tok)
            if tok2 != tok: out.append(tok2); continue
            m = re.match(r'^(.*?(?:\w[\w-]*="[^"]*"\s*)+\w[\w-]*=")([^"]*)$', tok)
            if m: out.append(m.group(1) + traduci_pezzo(m.group(2), D, usati)); continue
            m = re.match(r'^([^"<>]*)(".*)$', tok, re.S)   # ' nella timeline…">' : fine di un attributo
            if m and m.group(1).strip() in D: out.append(traduci_pezzo(m.group(1), D, usati) + m.group(2)); continue
            out.append(traduci_pezzo(tok, D, usati))
    return ''.join(out)

def serializza(val, q):
    if q == '`':
        return val.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    s = val.replace('\\', '\\\\').replace(q, '\\' + q).replace('\n', '\\n').replace('\r', '\\r').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    return q + s + q

def valori_dati():
    """tutte le stringhe dei dati della mappa (ancora in italiano)"""
    V = set()
    def w(o):
        if isinstance(o, str): V.add(o.strip())
        elif isinstance(o, dict):
            for k, v in o.items(): V.add(str(k).strip()); w(v)
        elif isinstance(o, list):
            for v in o: w(v)
    for f in ('core', 'cards', 'views', 'eras'): w(json.load(open(os.path.join(RADICE, 'holomap', 'data', f + '.json'))))
    return V

# confronti scritti come espressioni regolari nel codice, legati a frasi dell'interfaccia tradotte
REGEX = [  # Pietro: niente timeline nella versione inglese -> via la voce lilla della legenda
         ('<span><b class="dot" style="background:#cf9dff;box-shadow:0 0 6px #cf9dff"></b>appears in the timeline</span>', ''),
         # dati inglesi: holomap/data/en/ (versioni da data/en/versioni.json, sostituite in main)
         ("fetch('data/'+n+'.json?v='+v)", "fetch('data/en/'+n+'.json?v='+v)"),
         # confronti del codice con i dati scritti come espressioni regolari o inizi di nome (dati ora in inglese)
         ("n.startsWith('Iperrotta ')", "n.endsWith(' hyperlane')"), ("r.name.startsWith('Iperrotta ')", "r.name.endsWith(' hyperlane')"),
         ('/non catalogata/i', '/uncatalogued/i'), ('/non catalogat/i', '/uncatalogued/i'), ('/minore/i', '/minor planet/i'), ('/stazion/i', '/station/i'),
         ('/^Mondo natale di$/', '/^Homeworld of$/'), ('/^Specie native$/', '/^Native species$/'), ('/relitt/i', '/wreck/i'),
         ('/^lune\\b/i', '/^(uncatalogued )?moons\\b/i'),
         ("const W={due:2,tre:3,quattro:4,cinque:5,sei:6,sette:7,otto:8}", "const W={two:2,three:3,four:4,five:5,six:6,seven:7,eight:8}"),
         ('/\\b(due|tre|quattro|cinque|sei|sette|otto)\\s+lune\\b/', '/\\b(two|three|four|five|six|seven|eight)\\s+(?:[a-z-]+\\s+)?moons\\b/'),
         ('/^Oggetto/', '/^(Unspecified )?[Aa]stronomical object/'), ('/^Lun/', '/^Moon/'),
         ('/^(Pianeta|Oggetto)/', '/^(Planet|Minor planet|(Unspecified )?[Aa]stronomical object)\\b/'),
         ('/^Sistema/', '/^(System|Binary black hole system)/'),
         ('/^(Corpi in orbita|Pianeta)$/', '/^(Orbiting bodies|Planet)$/'),
         ('/\\s*\\(?aspetto stimato\\)?\\.?/gi', '/\\s*\\(?estimated appearance\\)?\\.?/gi'),
         ('/non si è acceso/', '/failed to power up/'),
         ("'luna':kind.toLowerCase()", "'moon':kind.toLowerCase()"),
         # ordine inglese: «Arkanis sector», non «Sector Arkanis» (senza ripetere se il nome contiene già «sector»)
         ("sec&&'Sector '+sec,s.sub&&'Subsector '+s.sub", "sec&&(/sector/i.test(sec)?sec:sec+' sector'),s.sub&&(/sector/i.test(s.sub)?s.sub:s.sub+' subsector')"),
         ("', sector '+sec", "', '+(/sector/i.test(sec)?sec:sec+' sector')"),
         # in italiano il tipo sta all'inizio del nome («Luna non catalogata», «Luna di Chandrila»); in inglese può stare in fondo
         # («Uncatalogued moon», «Chandrila's moon»): basta che il nome contenga la parola
         ("const rep=kind&&nm(b).toLowerCase().startsWith(kind.toLowerCase());", "const rep=kind&&new RegExp('\\\\b'+kind.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')+'\\\\b','i').test(nm(b));"),
         # filtro finale delle righe doppie nella scheda dei sistemi non esplorabili
         ("sp.filter(q=>!/^(Corpi in orbita|Pianeta|Lune|Asteroidi|Campi di asteroidi|Stazioni|Stazioni spaziali|Stazioni in orbita.*|Altri oggetti|Comete)$/.test(q[0]))",
          "sp.filter(q=>!/^(Orbiting bodies|Planet|Moons|Asteroids|Asteroid fields|Stations|Space stations|Orbiting stations.*|Other objects|Comets)$/.test(q[0]))"),
         # riconoscere il corpo che da' il nome al sistema con i nomi italiani (campo nit dei dati inglesi)
         ("FL.find(([b])=>NRMW(b.name)===NRMW(s.name))", "FL.find(([b])=>NRMW(b.nit||b.name)===NRMW(s.nit||s.name))"),
         ("FL.filter(([b])=>NRMW(b.name)!==NRMW(s.name))", "FL.filter(([b])=>NRMW(b.nit||b.name)!==NRMW(s.nit||s.name))"),
         ("(a==='Orbiting bodies'&&NRMW(b)===NRMW(s.name)&&", "(a==='Orbiting bodies'&&NRMW((C&&C.nitv&&C.nitv[b])||b)===NRMW(s.nit||s.name)&&"),
         ('/^[^.]{0,60}\\bstimat[aoie]\\.?$/i', '/^[^.]{0,60}\\bestimated\\b[^.]{0,40}\\.?$/i'),
         ('/occupat|membro|Consiglio|affiliat|base |mondo d/i', '/occupied|occupation|member|Council|affiliat|aligned|\\bbase\\b|homeworld|\\bworld\\b/i'),
         ('/^Clic per entrare/', '/^Click to enter/'), ('/^Clic per/', '/^Click to/'),
         # frasi composte nel codice con parti troppo corte per il dizionario (cambiate solo qui, nel punto esatto)
         ("a.slice(0,-1).join(', ')+' e '+a[a.length-1]", "a.slice(0,-1).join(', ')+' and '+a[a.length-1]"),
         ("${A.length===1?'sistema':'sistemi'}", "${A.length===1?'system':'systems'}"),
         ("<summary>${L.length} personaggi</summary>", "<summary>${L.length} characters</summary>"),
         ("(e.message||'errore')", "(e.message||'error')"),
         # testi scritti nel CSS
         ("content:'Nessuna era scelta'", "content:'No era selected'"), ("content:'Legenda ▾'", "content:'Legend ▾'"), ("content:'Chiudi ▴'", "content:'Close ▴'"),
         # elenco dalla A alla Z: i sistemi esplorabili si riconoscono dalla loro descrizione, che qui e' in inglese
         ("/^Sistema esplorabile/.test(it.m)", "/^Explorable system/.test(it.m)"), ("it.m.replace(/^Sistema esplorabile,?\\s*/,'')", "it.m.replace(/^Explorable system,?\\s*/,'')"),
         ('aria-label="Lingua · Language"', 'aria-label="Language · Lingua"')]

def main():
    D = dizionario(); usati = set()
    s = open(SRC).read()
    L = json.loads(subprocess.run(['node', os.path.join(QUI, 'letterali.js'), SRC], capture_output=True, text=True, check=True).stdout)
    # Le frasi del codice uguali a un valore dei dati prendono la stessa traduzione dei dati (memoria di dati_en.py):
    # cosi' i confronti del codice con i dati inglesi (kind==='Luna' -> 'Moon', chiavi degli oggetti...) restano veri.
    V = valori_dati()
    T = DE.memoria()
    dati_senza = sorted({x['val'].strip() for x in L if x['cmp'] and x['val'].strip() in V and x['val'].strip() not in T
                         and DE.ITALIANO.search(x['val'])})
    if dati_senza: print('ATTENZIONE: confronti del codice con dati ancora senza traduzione:', dati_senza)
    cambi = []
    for x in L:
        k = x['val'].strip()
        if k in V and (x['cmp'] or k in T):
            nv = x['val'].replace(k, T[k]) if k in T else x['val']
        else:
            nv = traduci_valore(x['val'], D, usati)
        if nv == x['val']: continue
        if x['q'] == '`':
            # TemplateElement: s..e copre solo il testo grezzo
            cambi.append((x['s'], x['e'], serializza(nv, '`')))
        else:
            cambi.append((x['s'], x['e'], serializza(nv, x['q'])))
    for a, b, t in sorted(cambi, reverse=True):
        s = s[:a] + t + s[b:]
    # HTML statico (fuori da script e style)
    pezzi = re.split(r'(<script[^>]*>.*?</script>|<style[^>]*>.*?</style>)', s, flags=re.S)
    for i in range(0, len(pezzi), 2):
        p = pezzi[i]
        p = re.sub(r'>([^<>]+)<', lambda m: '>' + H.escape(traduci_pezzo(H.unescape(m.group(1)), D, usati), quote=False) + '<' if H.unescape(m.group(1)).strip() in D else m.group(0), p)
        p = ATTR.sub(lambda m: f'{m.group(1)}={m.group(2)}{H.escape(traduci_pezzo(H.unescape(m.group(3)), D, usati), quote=False)}{m.group(2)}', p)
        pezzi[i] = p
    s = ''.join(pezzi)
    for a, b in REGEX:
        assert s.count(a) >= 1, 'espressione non trovata: ' + a
        s = s.replace(a, b)
    # elenchi di etichette delle righe delle schede scritti come espressioni regolari (/^(Stelle|Corpi in orbita|...)$/):
    # ai nomi italiani si aggiungono quelli inglesi della memoria, cosi' le righe dei dati inglesi vengono riconosciute
    def etichette(m):
        alts = m.group(1).split('|'); nuove = []
        for a in alts:
            for x in ([a[:-4] + 'a', a[:-4] + 'e'] if a.endswith('[ae]') else [a[:-2]] if a.endswith('.*') else [a]):
                en = T.get(x)
                if en and en != x: nuove.append(re.escape(en).replace('\\ ', ' ') + ('.*' if a.endswith('.*') else ''))
        return '/^(' + '|'.join(alts + [n for n in nuove if n not in alts]) + ')$/'
    s, k = re.subn(r"/\^\(((?:Stelle|Regione|Asteroidi|Stazioni)[^()/]*(?:\[ae\])?[^()/]*)\)\$/", etichette, s)
    assert k == 4, f'elenchi di etichette trovati: {k} (attesi 4)'
    # versioni dei file dati inglesi
    ver = json.load(open(os.path.join(RADICE, 'holomap', 'data', 'en', 'versioni.json')))
    for n, h in ver.items():
        s, k = re.subn(r'\["' + n + r'","[0-9a-f]{10}"\]', f'["{n}","{h}"]', s, count=1)
        assert k == 1, 'versione non trovata: ' + n
    s = testata(s)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    open(DST, 'w').write(s)
    mancanti = sorted(set(D) - usati)
    print(f'scritto {os.path.relpath(DST, RADICE)}: {len(cambi)} stringhe del codice cambiate, {len(usati)} voci usate su {len(D)}')
    if mancanti: print('voci del dizionario non trovate nella pagina:', len(mancanti), mancanti[:15])

def testata(s):
    """lingua, base per i file della mappa, titolo/descrizione/anteprima in inglese, collegamenti fra le lingue"""
    T = 'HOLOMAP · Interactive Star Wars Galaxy Map · Cambusa del Falcon'
    DESC = ('Interactive map of the Star Wars galaxy: over 6,500 star systems, explorable planets and moons, '
            'regions, sectors, hyperspace routes and the eras of the saga.')
    s = s.replace('<html lang="it">', '<html lang="en">', 1)
    s = re.sub(r'<title>.*?</title>', f'<title>{H.escape(T)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{H.escape(DESC)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITO}/en/holomap/">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="HOLOMAP · Interactive Star Wars Galaxy Map">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{H.escape(DESC)}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{SITO}/en/holomap/">', s, count=1)
    s = s.replace('<meta property="og:locale" content="it_IT">', '<meta property="og:locale" content="en_US">')
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "HOLOMAP · Interactive Star Wars Galaxy Map",
          "alternateName": ["Star Wars galaxy map", "Star Wars interactive map"], "url": f"{SITO}/en/holomap/", "inLanguage": "en",
          "description": DESC, "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": f"{SITO}/"}}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', s, count=1, flags=re.S)
    # selettore della lingua: qui la lingua attiva e' l'inglese
    it_on = '<a href="./" hreflang="it" lang="it" aria-current="true">IT</a><a href="../en/holomap/" hreflang="en" lang="en">EN</a>'
    assert s.count(it_on) == 1, 'selettore della lingua non trovato'
    s = s.replace(it_on, '<a href="./" hreflang="it" lang="it">IT</a><a href="../en/holomap/" hreflang="en" lang="en" aria-current="true">EN</a>')
    s = s.replace('creativecommons.org/licenses/by-sa/3.0/deed.it', 'creativecommons.org/licenses/by-sa/3.0/deed.en')
    # i file della mappa (data/, i/, img/, neb/) restano in /holomap/
    s = s.replace('<html lang="en">', '<html lang="en">\n<base href="../../holomap/">', 1)
    return s

if __name__ == '__main__':
    main()
