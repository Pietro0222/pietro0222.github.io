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

# 4. Esiti che parlano dei dati invece che della battaglia («Il testo non riporta l'esito») -> «Esito sconosciuto» (Pietro, 5/12/2026)
def esiti(o):
    e = o.get('e')
    if not isinstance(e, str): return
    v = e
    for a in ("Esito non documentato.", "Il testo disponibile non ne riporta l'esito.", "Esito non riportato."):
        if v == a: v = 'Esito sconosciuto.'
    for a in ("Il testo non riporta l'esito; ", "Il testo disponibile non ne riporta l'esito; "):
        if v.startswith(a): r = v[len(a):]; v = 'Esito sconosciuto. ' + r[:1].upper() + r[1:]
    v = v.replace('; il testo non indica un vincitore netto.', ', senza un vincitore netto.')
    if v != e: o['e'] = v; fatte.append('esito: ' + v[:60])
cammina(eras, esiti)

# 5-7. Singoli errori nelle ere
SOST_ERE = [
    # «gotra» è giusto (Wookieepedia: Fett gotra): annulla una correzione sbagliata del 5/12
    ('Vittoria della banda di Fett:', 'Vittoria della gotra di Fett:'),
    ('finì nelle mani della senatrice Yarua', 'finì nelle mani del senatore Yarua'),
    # Wookieepedia (Attack on the Kassina Outpost): vittoria imperiale di Pirro, vittoria strategica dell'Alleanza
    ('Vittoria ribelle: i dati imperiali sugli Alpha Droid furono cancellati',
     "Vittoria imperiale di Pirro, ma vittoria strategica dell'Alleanza Ribelle: i dati imperiali sugli Alpha Droid furono cancellati"),
]
def ere_testi(o):
    for k in ('e', 'x'):
        v = o.get(k)
        if isinstance(v, str):
            for a, b in SOST_ERE:
                if a in v and b not in v: v = v.replace(a, b); fatte.append('ere: ' + b[:50])
            o[k] = v
cammina(eras, ere_testi)
salva('eras', eras)

# 8. Basath: la luna di ghiaccio si chiama Basath (Wookieepedia «Basath»), non «Pianeta non catalogato»
cards = carica('cards')
b = cards.get('sysCards', {}).get('basath')
if b:
    vecchia = 'Conteneva la luna Pianeta non catalogato.'
    for o in [b] + (b.get('bodies') or []):
        if vecchia in (o.get('desc') or ''):
            o['desc'] = o['desc'].replace(vecchia, 'Conteneva Basath, una luna di ghiaccio.'); fatte.append('Basath: descrizione')
    for c in b.get('bodies') or []:
        if c.get('name') == 'Pianeta non catalogato': c['name'] = 'Basath'; fatte.append('Basath: nome della luna')

# 9. Valori ripetuti due volte nella stessa riga (una volta in inglese, una in italiano)
DOPPI = [('Eighth Brother, Ottavo Fratello', 'Eighth Brother'), ('Fifth Brother, Quinto Fratello', 'Fifth Brother'),
         ('Huwawan, Huwawani', 'Huwawani'), ('Una specie a base di mercurio, Specie a base di mercurio', 'Una specie a base di mercurio')]
def doppi(o):
    for k in ('astro', 'fisiche', 'sociali'):
        for riga in o.get(k) or []:
            if isinstance(riga, list) and len(riga) == 2 and isinstance(riga[1], str):
                for a, bb in DOPPI:
                    if a in riga[1]: riga[1] = riga[1].replace(a, bb); fatte.append('doppione: ' + bb)
for d in (cards, views):
    cammina(d, doppi)

# 10. Errori di grammatica nelle descrizioni trovati dai revisori
SOST_TESTI = [('dalla pericoloso campo', 'dal pericoloso campo'), ('Muro Tempesta eretta', 'Muro Tempesta eretto'),
              ('navigatore Talortai Udi Dis', 'navigatore talortai Udi Dis'), ('nel 204ª Ala Caccia', 'nella 204ª Ala Caccia'),
              ('fu inventato la lama di fase', 'fu inventata la lama di fase'), ('del 204ª Ala Caccia', 'della 204ª Ala Caccia'),
              ('Unione Tecnologica', 'Tecno Unione'),
              ("situato lungo la Slavers' Chain, che il Givin Drusil Bephorin individuò nei suoi calcoli", "situato lungo la Slavers' Chain; la givin Drusil Bephorin lo individuò nei suoi calcoli"),
              ("Storia\nPhatrong era il mondo natale dei Kyuzo, che sotto la forte gravità avevano sviluppato muscoli densi e riflessi rapidi. Divisi in numerose nazioni e regioni, i Kyuzo formavano una confederazione debole che eleggeva i senatori nel Senato della Repubblica Galattica e poi nel Senato Imperiale. Accanto ai governi esistevano i clovoc, ordini guerrieri con regole e tradizioni proprie che fornivano sicurezza e forze militari e che rappresentavano l'aspetto più noto della cultura kyuzo nella galassia.\n\nAbitanti\nDurante",
               "Abitanti\nPhatrong era il mondo natale dei Kyuzo, che sotto la forte gravità avevano sviluppato muscoli densi e riflessi rapidi. Divisi in numerose nazioni e regioni, i Kyuzo formavano una confederazione debole che eleggeva i senatori nel Senato della Repubblica Galattica e poi nel Senato Imperiale. Accanto ai governi esistevano i clovoc, ordini guerrieri con regole e tradizioni proprie che fornivano sicurezza e forze militari e che rappresentavano l'aspetto più noto della cultura kyuzo nella galassia.\n\nStoria\nDurante"),   # Phatrong: titoli Storia/Abitanti scambiati
              ('Quando il pianeta Csaplar fu preso di mira', 'Quando la città di Csaplar fu presa di mira'),   # Csaplar è la capitale di Csilla
              ('del settore Ammasso Minos', "dell'Ammasso Minos"), ('del settore Spazio Chiss', 'dello Spazio Chiss'), ('del settore Pacanth Reach', 'del Pacanth Reach'),
              ('rivelarono in una riunione segreta i piani per la battaglia di Endor.', "rivelarono in una riunione segreta che l'Impero stava costruendo una seconda Morte Nera."),   # Zastiga, Wookieepedia
              ("originario del pianeta.\n\nAbitanti\nL'attività dei ribelli", "originario del pianeta.\n\nStoria\nL'attività dei ribelli"),
              ('Dalna—Sump', 'Dalna–Sump'),
              ('Lo scoutmaster Raylond Shay sosteneva di avervi preso un blaster agli insorti.', 'Lo scoutmaster Raylond Shay sosteneva di esservi stato colpito a una gamba da un colpo di blaster degli insorti.'),
              ('attraversato dagli Tunnel di Shaltin', 'attraversato dai Tunnel di Shaltin'),
              ("ricoperta di foreste e dotato di un'atmosfera", "ricoperta di foreste e dotata di un'atmosfera"),
              ('si recarono sulla luna per salvarle.', 'si recarono sulla luna per salvarli.'),
              ('liberarono le senatrici Padmé Amidala e Yarua', 'liberarono i senatori Padmé Amidala e Yarua'),
              ('si trovava nel settore Hapes Cluster', "si trovava nell'Hapes Cluster"),
              ('fazione imperiale scissionista guidata dal capitano Oultovar Misk', 'fazione imperiale scissionista, guidato dal capitano Oultovar Misk'),
              ('Il sistema Tertiary Usaita, una nana rossa circondata', 'La nana rossa del sistema Tertiary Usaita, circondata'),
              ('del cacciatore di taglie theelin Latts Razzi', 'della cacciatrice di taglie theelin Latts Razzi'),
              ("l'archeologo Theelin Loreth", "l'archeologo theelin Loreth"),
              ('Usaita, circondata quasi solo da polveri e rocce, era segnalato', 'Usaita, circondata quasi solo da polveri e rocce, era segnalata'),
              ("l'Orlo Interno si sovrappongono", "l'Orlo Interno si sovrappone"),
              ("l'Orlo Interno incontravano", "l'Orlo Interno incontrava"),
              ("l'Orlo Interno si sovrapponevano", "l'Orlo Interno si sovrapponeva"),
              ("trasformato il tempio nell'Palazzo Imperiale", 'trasformato il tempio nel Palazzo Imperiale'),
              ("stellare dell'Zeemacht Cluster", 'stellare dello Zeemacht Cluster'),
              ("mondo natale dell'omonima specie.\n\nGli ultimi esemplari erano morti insieme al loro mondo natale.", "mondo natale dell'omonima specie."),
              ('resa inservibile dalla derivava galattica', 'resa inservibile dalla deriva galattica'),
              ('la Corsa Commerciale Triellus', 'la Rotta Commerciale Triellus'),
              ("dell'Orlo Intermedio e dei Confini Occidentali", "dell'Orlo Intermedio e dei Western Reaches"),
              ("dell'Orlo Esterno e dei Confini Occidentali", "dell'Orlo Esterno e dei Western Reaches"),
              ('Uno dei sette pianeti del sistema Chandrila:', 'Uno degli almeno sette pianeti del sistema Chandrila:'),
              (" In epoca imperiale la 15th Deep Core Reserve Fleet gestiva un posto di blocco con interdizione iperspaziale sull'unica rotta conosciuta fra il sistema Empress Teta e l'interno del Nucleo Profondo.\n\nL'era imperiale\n", "\n\nL'era imperiale\nSotto l'Impero Galattico la 15th Deep Core Reserve Fleet gestiva un posto di blocco con interdizione iperspaziale sull'unica rotta conosciuta fra il sistema Empress Teta e l'interno del Nucleo Profondo. "),
              ('90.000.000.000.000 (132 BBY; stima)', '2.981.780.000.000 (132 BBY; stima)'),
              ('smascherò il clone Fives', 'si rivelò al clone Fives'),
              ("l'umano Valon Jom Lariin disse", 'Jom Lariin, umano di Valo, disse'),
              ('la combattente della Resistenza Shriv Suurgav', 'il combattente della Resistenza Shriv Suurgav'),
              ('Hask aveva ucciso Gleb; catturate, assistettero', 'Hask aveva ucciso Gleb; catturati, assistettero'),
              ("\n\nSotto l'Impero Galattico il pianeta sostenne l'Imperatore Palpatine, pur ospitando un movimento di resistenza clandestino. Dopo la battaglia di Endor, nel 4 ABY, fu preso di mira dalla flotta imperiale nell'ambito dell'Operazione Cinder e in seguito passò sotto il controllo del residuo imperiale dei sistemi interni; nel 34 ABY era invece un mondo membro della Nuova Repubblica, rappresentato in Senato da Thanlis Depallo.", ''),
              ("\n\nDescrizione\nSecondo la leggenda su Bathoris sorgeva un tempio Jedi, dove il Cavaliere Jedi Bran Ath'Morath sconfisse il Signore dei Sith Darth Caldoth, che aveva attaccato il tempio di sorpresa. Verso il 362 BBY la Repubblica Galattica vi manteneva una stazione d'ascolto; quell'anno una squadra di Pathfinder della Repubblica, che indagava sulla morte di un Maestro Jedi, scoprì che anche una squadra di comunicazioni era stata uccisa sulla luna.", ''),
              ("\n\nDescrizione\nIl pianeta era governato dalla famiglia reale hynestiana. Durante l'Alta Repubblica vi sorgeva un avamposto del tempio Jedi, affidato al Maestro Jedi Stellan Gios.", ''),
              ("\n\nNel 3 BBY Lonera fu presa in considerazione come sede di un'accademia imperiale di ingegneria e progettazione aeronautica. Nell'era della Nuova Repubblica il pianeta era rappresentato nel Senato Galattico dal senatore Varish Vicly.", ''),
              ('tra le Colonie e il Taglio', 'tra le Colonie e la Slice'),
              ("dell'Orlo Interno e del Taglio", "dell'Orlo Interno e della Slice"),
              ("nell'Orlo Interno e nel Taglio", "nell'Orlo Interno e nella Slice"),
              ('Caratteristiche\nNelle settimane successive alla ba', 'Storia\nNelle settimane successive alla ba'),
              ('dal direttore Luta', 'dalla direttrice Luta'),
              ('Leia Organa lo corruppe', 'Leia Organa la corruppe'),
              ("per entrare nell'Corpo Caccia", 'per entrare nel Corpo Caccia'),
              ('mandò il suo protetto, il tenente comandante Ellian Zahra, a eliminarlo, prestandogli', 'mandò la sua protetta, il tenente comandante Ellian Zahra, a eliminarlo, prestandole'),
              ('guidati dal corelliano Kalifa, che fu ucciso,', 'guidati dalla corelliana Kalifa, che fu uccisa,'),
              ("la governatrice Arihnda Pryce e l'agente Kallus tesero una trappola", "la governatrice Arihnda Pryce e l'istruttore Goran tesero una trappola"),
              ("dell'Accademia Imperiale di Coruscant", "dell'Accademia Reale Imperiale di Coruscant"),
              ('Tempio Jedi (Giardino Sacro), Un insediamento, Un villaggio banchiiano', 'Tempio Jedi, Un insediamento, Un villaggio banchiiano'),
              ("Il governatore Arihnda Pryce e l'istruttore Goran", "La governatrice Arihnda Pryce e l'istruttore Goran"),
              ('Nel 5 ABY i caccia TIE della 204ª Ala Caccia Imperiale vi recuperarono relitti dagli anelli orbitali.', "Nel 5 ABY l'incrociatore portacaccia Aerie della 204ª Ala Caccia Imperiale vi recuperò relitti di caccia TIE dagli anelli orbitali."),
              ('D.A.G.G.R.', 'D.A.A.G.R.'),
              ('Mand’alor', "Mand'alor"),
              ('e le Geonosiane si ripresero le bombe', 'e le due non riuscirono a riprendersi le bombe dai Geonosiani'),
              ('era più grande della prima, larga 160 km, e fu costruita', 'era più grande della prima, che misurava 160 km di diametro, e fu costruita'),
              ('compresa il tenente anziano della Marina Imperiale Iden Versio', 'compresa la tenente anziana della Marina Imperiale Iden Versio'),
              ('e Palpatine cercò di proteggerlo dalle conseguenze politiche', 'e Palpatine cercò di proteggere Tarkin dalle conseguenze politiche'),
              ("dall'Tecno Unione", 'dalla Tecno Unione'),
              ("\n\nStoria\nNel 132 BBY la Maestra Jedi Indara era di stanza in un villaggio di Ueda. L'assassina sensibile alla Forza Mae Aniseya la rintracciò in un locale e la sfidò, attaccando diversi avventori finché Indara non intervenne per fermarla; Mae la uccise nello scontro che seguì.\n\nStoria\nUn tempo Ueda era sede di redditizie attività di taglio e lavorazione del legname, e i predoni attaccavano il pianeta per impadronirsi dei materiali lavorati. Nel 132 BBY Ueda era entrato a far parte della Repubblica da meno di ottant'anni e quelle attività erano cessate. Quell'anno l'assassina sith Mae-ho Aniseya vi uccise la Maestra Jedi Indara a Point Ueda.", "\n\nStoria\nUn tempo Ueda era sede di redditizie attività di taglio e lavorazione del legname, e i predoni attaccavano il pianeta per impadronirsi dei materiali lavorati. Nel 132 BBY Ueda era entrato a far parte della Repubblica da meno di ottant'anni e quelle attività erano cessate.\n\nNel 132 BBY la Maestra Jedi Indara era di stanza in un villaggio di Ueda. L'assassina sensibile alla Forza Mae Aniseya la rintracciò in un locale e la sfidò, attaccando diversi avventori finché Indara non intervenne per fermarla; Mae la uccise nello scontro che seguì."),
              ("Durante l'Alta Repubblica l'esploratrice Lene Kostana e il Maestro Jedi Sifo-Dyas si recarono su Rishi", "Durante l'era della Repubblica la Maestra Jedi Lene Kostana e il suo padawan Sifo-Dyas si recarono su Rishi"),
              ('con i comandanti Cody e Rex', 'con il comandante Cody e il capitano Rex'),
              ("nella parte dei Nuovl'Orlo Esterno", "nella parte dei Nuovi Territori dell'Orlo Esterno"),
              ('Yarrum era un corpo del sistema Tenoo', 'Yarrum era un pianeta del sistema Tenoo'),
              ('con Star Destroyer in orbita', 'con almeno uno Star Destroyer in orbita'),
              ('ne scrisse nel suo diario, pubblicato dopo il 35 ABY.', 'ne scrisse nel suo diario, pubblicato non prima del 35 ABY.'),
              ('allevavano i kirruk', 'dipendevano dai kirruk nativi'),
              ('la giornalista Kitrin Braves', "l'autrice Kitrin Braves"),
              ('Outland Regional Security Force', 'Outland Regions Security Force'),
              ('Dopo Endor la pirata Eleodie Maracavanya, con il Super Star Destroyer Annihilator, divenne la «regina pirata dello Spazio Selvaggio».', 'Dopo Endor Eleodie Maracavanya, a capo di una ciurma di pirati e con il Super Star Destroyer Annihilator, divenne noto come «sovrano pirata dello Spazio Selvaggio».'),   # Wookieepedia: Eleodie è non binario, il titolo è «pirate ruler»
              ('Castell era la patria di Gossam Shu Mai,', 'Castell era la patria della gossam Shu Mai,'),   # gossam è la specie
              ('62% Zygerrian, 14% Thalassian', '62% Zygerrian, 21% umani, 14% Thalassian'),   # Kowak, infobox Wookieepedia
              ('il pirata ishi tib Pendewqell vi si rifugiò.', 'il pirata ishi tib Pendewqell pensò di rifugiarvisi.'),   # Wasco, Wookieepedia
              ('colpita nel 232 BBY da un\'Emergenza del Grande Disastro', 'colpita nel 232 BBY da un\'Emersione del Grande Disastro'),
              ('esseri che i nativi credevano divini', 'esseri che i nativi credevano spiriti'),   # Ridlay, Wookieepedia: spirits
              ('vicino alla Nihil Zona di Occlusione', 'vicino alla Zona di Occlusione dei Nihil'),
              ('il Maestro Jedi Jora Malli andava matto', 'la Maestra Jedi Jora Malli andava matta'),   # Wookieepedia: she/her
              ('; la pagina non vi colloca alcun sistema.', '.'),   # nota redazionale rimasta nel testo (Black Nebula)
              ('dove si rifugiarono Lourna Dee e altri Nihil.', 'dove Lourna Dee e alcuni Jedi si recarono in cerca di Muglan Tarantyne.'),  # Lanjer, Wookieepedia
              ]
import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import termini_it   # nomi italiani ufficiali (fase G)
def _sost(v):
    for a, bb in SOST_TESTI:
        if a in v: v = v.replace(a, bb); fatte.append('testo: ' + bb[:60])
    w = termini_it.applica(v)
    if w != v: fatte.append('nome: ' + w[:60]); v = w
    return v
_FISSI = {'src', 'fonti', 'u', 'url'}   # titoli e indirizzi di Wookieepedia: non si traducono (L.src fa il collegamento)
def testi(o):
    nome0 = o.get('name') if isinstance(o.get('name'), str) else None
    for k, v in list(o.items()):
        if k in _FISSI: continue
        if isinstance(v, str): o[k] = _sost(v)
        elif isinstance(v, list):   # righe delle schede [etichetta, valore]
            for i, riga in enumerate(v):
                if isinstance(riga, list) and len(riga) == 2 and isinstance(riga[1], str):
                    riga[1] = _sost(riga[1])
                    if isinstance(riga[0], str): riga[0] = termini_it.applica(riga[0])   # coppie di nomi (incroci delle rotte)
                elif isinstance(riga, str): v[i] = _sost(riga)   # paragrafi delle rotte (lore)
    # nome tradotto uguale all'alias italiano (es. «Anello di Kafrene»): l'alias diventa il nome originale, utile alla ricerca
    if nome0 and o.get('alias') and o['alias'] == o.get('name') and nome0 != o['name']: o['alias'] = nome0
core = carica('core')
for d in (cards, views, core, eras):
    cammina(d, testi)
salva('eras', eras)
# le schede delle rotte sono indicizzate per nome: la chiave va corretta come il nome della rotta, o la scheda resta vuota
for d in (cards, views, core):
    if isinstance(d.get('routeLore'), dict):
        d['routeLore'] = {_sost(k): v for k, v in d['routeLore'].items()}
_nomi = {r['name'] for r in core['routes']}
assert all(k in _nomi for k in cards.get('routeLore', {})), [k for k in cards['routeLore'] if k not in _nomi]

# 10b. Correzioni dei fatti e dell'italiano scheda per scheda (fase G: controllo di ogni testo sugli articoli di Wookieepedia)
#      dati in scripts/dati_correzioni/fatti_it.json: id della scheda, percorso, frammento vecchio → nuovo
def _nodo(radice, percorso):
    padre, chiave, o = None, None, radice
    for tok in re.findall(r'[^.\[\]]+|\[\d+\]', percorso)[1:]:
        k = int(tok[1:-1]) if tok.startswith('[') else tok
        if isinstance(o, dict) and isinstance(k, str) and k in o or isinstance(o, list) and isinstance(k, int) and k < len(o):
            padre, chiave, o = o, k, o[k]
        else: return None, None, None
    return padre, chiave, o
def _rx(v):
    a = r'(?<!\w)' if re.match(r'\w', v) else ''
    b = r'(?!\w)' if re.search(r'\w$', v) else ''
    return re.compile(a + re.escape(v) + b)
def _sub(t, v, n):
    return _rx(v).sub(lambda m: n, t)
def _cap(t):
    t = re.sub(r'  +', ' ', t).strip()
    return t[:1].upper() + t[1:] if t[:1].islower() else t
def _cambia(padre, chiave, o, v, n):
    """applica la correzione a un testo o a una riga [etichetta, valore]; vero se ha cambiato qualcosa"""
    if isinstance(o, str):
        if o.strip() == v.strip() and n == '' and isinstance(padre, list): padre[chiave] = None; return True   # elemento da togliere
        if _rx(v).search(o) and not (v in n and n in o):
            padre[chiave] = re.sub(r'  +', ' ', _sub(o, v, n)).strip(); return True
        return False
    if isinstance(o, list) and len(o) == 2 and all(isinstance(x, str) for x in o):
        riga = o[0] + ': ' + o[1]
        if (v == riga or (v.startswith(o[0] + ': ') and _rx(v).search(riga))) and not (v in n and n in riga):
            if n == '': padre[chiave] = None; return True          # riga da togliere (si pulisce dopo)
            if n.startswith(o[0] + ': '): o[1] = _cap(_sub(riga, v, n)[len(o[0]) + 2:]); return True
            if v == riga and ': ' in n: o[0], o[1] = n.split(': ', 1); o[1] = _cap(o[1]); return True   # cambia anche l'etichetta
        if _rx(v).search(o[1]) and not (v in n and n in o[1]):
            o[1] = _cap(_sub(o[1], v, n).strip(' ,;'))
            if not o[1] and isinstance(padre, list): padre[chiave] = None   # riga rimasta vuota
            return True
    return False
def _uguali(o, orig, v, n):
    """applica la correzione ai testi identici a quello corretto (lo stesso testo nella carta e nella vista)"""
    if isinstance(o, dict): it = list(o.items())
    elif isinstance(o, list): it = list(enumerate(o))
    else: return
    for c, x in it:
        t = (x[0] + ': ' + x[1]) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x) else x
        if t == orig: _cambia(o, c, x, v, n)
        elif isinstance(x, (dict, list)): _uguali(x, orig, v, n)
def _tutti(o, v, n):
    """applica la correzione a ogni testo della scheda (lo stesso testo può stare in più viste)"""
    k = 0
    if isinstance(o, dict):
        for c, x in list(o.items()):
            k += _cambia(o, c, x, v, n) or _tutti(x, v, n)
    elif isinstance(o, list):
        for c, x in enumerate(list(o)):
            k += _cambia(o, c, x, v, n) or _tutti(x, v, n)
    return k
_sysc = {s_['id']: s_ for s_ in core['systems']}
_FATTI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dati_correzioni', 'fatti_it.json')))
for _giro in range(3):   # alcune correzioni diventano applicabili dopo altre della stessa scheda
  mancate = []
  for e in _FATTI:
    v, n = termini_it.applica(e['vecchio'] or ''), termini_it.applica(e['nuovo'] or '')
    if not v: continue
    radice = e['percorso'].split('.')[0].split('[')[0]
    i = e['id']
    if i.startswith('rotta:'): R = {'routeLore': cards['routeLore'].get(termini_it.applica(i[6:]))}
    elif i.startswith('regione:'): R = {'regLore': (core.get('regLore') or {}).get(i[8:])}
    else: R = {'cards': cards['sysCards'].get(i), 'views': views['sysViews'].get(i), 'core': _sysc.get(i)}
    T_ = R.get(radice)
    if T_ is None: mancate.append(('scheda?', e)); continue
    # 1) nel punto indicato; 2) negli stessi testi copiati altrove nella scheda (carta e vista); 3) se il punto è cambiato, ovunque nella scheda
    padre, chiave, o = _nodo({'_': T_}, 'x._.' + e['percorso'].split('.', 1)[1]) if '.' in e['percorso'] else ({'_': T_}, '_', T_)
    orig = (o[0] + ': ' + o[1]) if isinstance(o, list) and len(o) == 2 and all(isinstance(x, str) for x in o) else o
    if o is not None and isinstance(orig, str) and _cambia(padre, chiave, o, v, n):
        if not (n == '' and orig == o): _uguali(R, orig, v, n)   # un elemento tolto da un elenco non si toglie anche dalle sue copie
        fatte.append('fatto: ' + i); continue
    if n and _tutti(R, v, n): fatte.append('fatto: ' + i); continue
    testi_ = []
    def _raccogli(o):
        if isinstance(o, str): testi_.append(o)
        elif isinstance(o, dict): [_raccogli(x) for x in o.values()]
        elif isinstance(o, list):
            if len(o) == 2 and all(isinstance(x, str) for x in o): testi_.append(o[0] + ': ' + o[1])
            else: [_raccogli(x) for x in o]
    _raccogli(R)
    gia = not any(_rx(v).search(t) and not (v in n and n in t) for t in testi_)   # già applicata
    if not gia and n: mancate.append(('testo?', e))
def _pulisci(o):
    if isinstance(o, dict): [_pulisci(x) for x in o.values()]
    elif isinstance(o, list):
        if None in o: o[:] = [x for x in o if x is not None]
        [_pulisci(x) for x in o]
for d_ in (cards, views, core): _pulisci(d_)
for m, e in mancate: print('correzione non applicata', m, e['id'], e['percorso'], (e['vecchio'] or '')[:60])
salva('core', core)

# 11. Righe delle schede copiate per errore da un altro corpo (revisori fase D): si tolgono
RIGHE_DA_TOGLIERE = [
    ('Specie presenti', 'Umani, Caphex, Cyclorriani, Mohseniani, Mythrol, Reesariani, Shahkirin, Talpiddiani, Tarsunt', 'Ajara'),   # sono di Ajan Kloss
    ('Fauna', 'Aglis flyer, Falena apono, Gushiro, Kama bird, Robuma, Ronga bug, Slygel, Varaki, Ratto yubesho', 'Toshaal'),          # sono di Toshara
]
def righe(o):
    if o.get('name') not in {n for _, _, n in RIGHE_DA_TOGLIERE}: return
    for box in (o, o.get('info') or {}):
        for k in ('astro', 'fisiche', 'sociali'):
            v = box.get(k)
            if isinstance(v, list):
                nv = [r for r in v if not (isinstance(r, list) and len(r) == 2 and (r[0], r[1], o['name']) in RIGHE_DA_TOGLIERE)]
                if len(nv) < len(v): box[k] = nv; fatte.append('riga tolta: ' + o['name'])
for d in (cards, views):
    cammina(d, righe)
salva('cards', cards); salva('views', views)

# versioni dei file dati nella pagina
p = open(PAGINA).read()
for n in ('core', 'cards', 'views', 'eras', 'images'):
    h = hashlib.sha1(open(os.path.join(DATI, n + '.json'), 'rb').read()).hexdigest()[:10]
    p = re.sub(r'\["' + n + r'","[0-9a-f]{10}"\]', f'["{n}","{h}"]', p, count=1)
open(PAGINA, 'w').write(p)
print('\n'.join(fatte) if fatte else 'nessuna correzione da fare (gia\' applicate)')
