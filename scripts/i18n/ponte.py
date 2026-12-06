#!/usr/bin/env python3
"""Ponte fra le correzioni ai dati italiani (scripts/correzioni_dati.py) e la memoria di traduzione.
Quando una frase italiana viene corretta, la sua traduzione gia' rivista resta valida (o va cambiata allo stesso modo):
per ogni frase in memoria che contiene il testo vecchio si aggiunge la frase corretta con la traduzione aggiornata.
Scrive scripts/i18n/memoria/zz_ponte.json. Uso: python3 scripts/i18n/ponte.py"""
import json, os, glob, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import termini_it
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
    ("Storia\nPhatrong era il mondo natale dei Kyuzo, che sotto la forte gravità avevano sviluppato muscoli densi e riflessi rapidi. Divisi in numerose nazioni e regioni, i Kyuzo formavano una confederazione debole che eleggeva i senatori nel Senato della Repubblica Galattica e poi nel Senato Imperiale. Accanto ai governi esistevano i clovoc, ordini guerrieri con regole e tradizioni proprie che fornivano sicurezza e forze militari e che rappresentavano l'aspetto più noto della cultura kyuzo nella galassia.\n\nAbitanti\nDurante", "Abitanti\nPhatrong era il mondo natale dei Kyuzo, che sotto la forte gravità avevano sviluppato muscoli densi e riflessi rapidi. Divisi in numerose nazioni e regioni, i Kyuzo formavano una confederazione debole che eleggeva i senatori nel Senato della Repubblica Galattica e poi nel Senato Imperiale. Accanto ai governi esistevano i clovoc, ordini guerrieri con regole e tradizioni proprie che fornivano sicurezza e forze militari e che rappresentavano l'aspetto più noto della cultura kyuzo nella galassia.\n\nStoria\nDurante", 'History\nPhatrong was the homeworld of the Kyuzo, who in the heavy gravity had evolved dense muscles and fast reflexes. Divided into many countries and regions, the Kyuzo formed a loose confederation that elected senators to the Senate of the Galactic Republic and later to the Imperial Senate. Alongside the governments there were the clovocs, warrior orders with their own rules and traditions that provided security and military forces and were the best-known aspect of Kyuzo culture in the galaxy.\n\nInhabitants\nDuring', 'Inhabitants\nPhatrong was the homeworld of the Kyuzo, who in the heavy gravity had evolved dense muscles and fast reflexes. Divided into many countries and regions, the Kyuzo formed a loose confederation that elected senators to the Senate of the Galactic Republic and later to the Imperial Senate. Alongside the governments there were the clovocs, warrior orders with their own rules and traditions that provided security and military forces and were the best-known aspect of Kyuzo culture in the galaxy.\n\nHistory\nDuring'),
    ('Quando il pianeta Csaplar fu preso di mira', 'Quando la città di Csaplar fu presa di mira', None, None),
    ('del settore Ammasso Minos', "dell'Ammasso Minos", None, None), ('del settore Spazio Chiss', 'dello Spazio Chiss', None, None), ('del settore Pacanth Reach', 'del Pacanth Reach', None, None),
    ('rivelarono in una riunione segreta i piani per la battaglia di Endor.', "rivelarono in una riunione segreta che l'Impero stava costruendo una seconda Morte Nera.", None, None),
    ("originario del pianeta.\n\nAbitanti\nL'attività dei ribelli", "originario del pianeta.\n\nStoria\nL'attività dei ribelli", None, None),
    ('Dalna—Sump', 'Dalna–Sump', None, None),
    ('Lo scoutmaster Raylond Shay sosteneva di avervi preso un blaster agli insorti.', 'Lo scoutmaster Raylond Shay sosteneva di esservi stato colpito a una gamba da un colpo di blaster degli insorti.', None, None),
    ('attraversato dagli Tunnel di Shaltin', 'attraversato dai Tunnel di Shaltin', None, None),
    ("ricoperta di foreste e dotato di un'atmosfera", "ricoperta di foreste e dotata di un'atmosfera", None, None),
    ('si recarono sulla luna per salvarle.', 'si recarono sulla luna per salvarli.', None, None),
    ('liberarono le senatrici Padmé Amidala e Yarua', 'liberarono i senatori Padmé Amidala e Yarua', None, None),
    ('si trovava nel settore Hapes Cluster', "si trovava nell'Hapes Cluster", None, None),
    ('fazione imperiale scissionista guidata dal capitano Oultovar Misk', 'fazione imperiale scissionista, guidato dal capitano Oultovar Misk', None, None),
    ('Il sistema Tertiary Usaita, una nana rossa circondata', 'La nana rossa del sistema Tertiary Usaita, circondata', None, None),
    ('del cacciatore di taglie theelin Latts Razzi', 'della cacciatrice di taglie theelin Latts Razzi', None, None),
    ("l'archeologo Theelin Loreth", "l'archeologo theelin Loreth", None, None),
    ('Usaita, circondata quasi solo da polveri e rocce, era segnalato', 'Usaita, circondata quasi solo da polveri e rocce, era segnalata', None, None),
    ("l'Orlo Interno si sovrappongono", "l'Orlo Interno si sovrappone", None, None),
    ("l'Orlo Interno incontravano", "l'Orlo Interno incontrava", None, None),
    ("l'Orlo Interno si sovrapponevano", "l'Orlo Interno si sovrapponeva", None, None),
    ("trasformato il tempio nell'Palazzo Imperiale", 'trasformato il tempio nel Palazzo Imperiale', None, None),
    ("stellare dell'Zeemacht Cluster", 'stellare dello Zeemacht Cluster', None, None),
    ("mondo natale dell'omonima specie.\n\nGli ultimi esemplari erano morti insieme al loro mondo natale.", "mondo natale dell'omonima specie.", None, None),
    ('resa inservibile dalla derivava galattica', 'resa inservibile dalla deriva galattica', None, None),
    ('la Corsa Commerciale Triellus', 'la Rotta Commerciale Triellus', None, None),
    ("dell'Orlo Intermedio e dei Confini Occidentali", "dell'Orlo Intermedio e dei Western Reaches", None, None),
    ("dell'Orlo Esterno e dei Confini Occidentali", "dell'Orlo Esterno e dei Western Reaches", None, None),
    ('Uno dei sette pianeti del sistema Chandrila:', 'Uno degli almeno sette pianeti del sistema Chandrila:', None, None),
    (" In epoca imperiale la 15th Deep Core Reserve Fleet gestiva un posto di blocco con interdizione iperspaziale sull'unica rotta conosciuta fra il sistema Empress Teta e l'interno del Nucleo Profondo.\n\nL'era imperiale\n", "\n\nL'era imperiale\nSotto l'Impero Galattico la 15th Deep Core Reserve Fleet gestiva un posto di blocco con interdizione iperspaziale sull'unica rotta conosciuta fra il sistema Empress Teta e l'interno del Nucleo Profondo. ", None, None),
    ('90.000.000.000.000 (132 BBY; stima)', '2.981.780.000.000 (132 BBY; stima)', None, None),
    ('smascherò il clone Fives', 'si rivelò al clone Fives', None, None),
    ("l'umano Valon Jom Lariin disse", 'Jom Lariin, umano di Valo, disse', None, None),
    ('la combattente della Resistenza Shriv Suurgav', 'il combattente della Resistenza Shriv Suurgav', None, None),
    ('Hask aveva ucciso Gleb; catturate, assistettero', 'Hask aveva ucciso Gleb; catturati, assistettero', None, None),
    ("\n\nSotto l'Impero Galattico il pianeta sostenne l'Imperatore Palpatine, pur ospitando un movimento di resistenza clandestino. Dopo la battaglia di Endor, nel 4 ABY, fu preso di mira dalla flotta imperiale nell'ambito dell'Operazione Cinder e in seguito passò sotto il controllo del residuo imperiale dei sistemi interni; nel 34 ABY era invece un mondo membro della Nuova Repubblica, rappresentato in Senato da Thanlis Depallo.", '', None, None),
    ("\n\nDescrizione\nSecondo la leggenda su Bathoris sorgeva un tempio Jedi, dove il Cavaliere Jedi Bran Ath'Morath sconfisse il Signore dei Sith Darth Caldoth, che aveva attaccato il tempio di sorpresa. Verso il 362 BBY la Repubblica Galattica vi manteneva una stazione d'ascolto; quell'anno una squadra di Pathfinder della Repubblica, che indagava sulla morte di un Maestro Jedi, scoprì che anche una squadra di comunicazioni era stata uccisa sulla luna.", '', None, None),
    ("\n\nDescrizione\nIl pianeta era governato dalla famiglia reale hynestiana. Durante l'Alta Repubblica vi sorgeva un avamposto del tempio Jedi, affidato al Maestro Jedi Stellan Gios.", '', None, None),
    ("\n\nNel 3 BBY Lonera fu presa in considerazione come sede di un'accademia imperiale di ingegneria e progettazione aeronautica. Nell'era della Nuova Repubblica il pianeta era rappresentato nel Senato Galattico dal senatore Varish Vicly.", '', None, None),
    ('tra le Colonie e il Taglio', 'tra le Colonie e la Slice', None, None),
    ("dell'Orlo Interno e del Taglio", "dell'Orlo Interno e della Slice", None, None),
    ("nell'Orlo Interno e nel Taglio", "nell'Orlo Interno e nella Slice", None, None),
    ('Caratteristiche\nNelle settimane successive alla ba', 'Storia\nNelle settimane successive alla ba', None, None),
    ('dal direttore Luta', 'dalla direttrice Luta', None, None),
    ('Leia Organa lo corruppe', 'Leia Organa la corruppe', None, None),
    ("per entrare nell'Corpo Caccia", 'per entrare nel Corpo Caccia', None, None),
    ('mandò il suo protetto, il tenente comandante Ellian Zahra, a eliminarlo, prestandogli', 'mandò la sua protetta, il tenente comandante Ellian Zahra, a eliminarlo, prestandole', None, None),
    ('guidati dal corelliano Kalifa, che fu ucciso,', 'guidati dalla corelliana Kalifa, che fu uccisa,', None, None),
    ("la governatrice Arihnda Pryce e l'agente Kallus tesero una trappola", "la governatrice Arihnda Pryce e l'istruttore Goran tesero una trappola", None, None),
    ("dell'Accademia Imperiale di Coruscant", "dell'Accademia Reale Imperiale di Coruscant", None, None),
    ('Tempio Jedi (Giardino Sacro), Un insediamento, Un villaggio banchiiano', 'Tempio Jedi, Un insediamento, Un villaggio banchiiano', None, None),
    ("Il governatore Arihnda Pryce e l'istruttore Goran", "La governatrice Arihnda Pryce e l'istruttore Goran", None, None),
    ('Nel 5 ABY i caccia TIE della 204ª Ala Caccia Imperiale vi recuperarono relitti dagli anelli orbitali.', "Nel 5 ABY l'incrociatore portacaccia Aerie della 204ª Ala Caccia Imperiale vi recuperò relitti di caccia TIE dagli anelli orbitali.", None, None),
    ('D.A.G.G.R.', 'D.A.A.G.R.', None, None),
    ('Mand’alor', "Mand'alor", None, None),
    ('e le Geonosiane si ripresero le bombe', 'e le due non riuscirono a riprendersi le bombe dai Geonosiani', None, None),
    ('era più grande della prima, larga 160 km, e fu costruita', 'era più grande della prima, che misurava 160 km di diametro, e fu costruita', None, None),
    ('compresa il tenente anziano della Marina Imperiale Iden Versio', 'compresa la tenente anziana della Marina Imperiale Iden Versio', None, None),
    ('e Palpatine cercò di proteggerlo dalle conseguenze politiche', 'e Palpatine cercò di proteggere Tarkin dalle conseguenze politiche', None, None),
    ("dall'Tecno Unione", 'dalla Tecno Unione', None, None),
    ("\n\nStoria\nNel 132 BBY la Maestra Jedi Indara era di stanza in un villaggio di Ueda. L'assassina sensibile alla Forza Mae Aniseya la rintracciò in un locale e la sfidò, attaccando diversi avventori finché Indara non intervenne per fermarla; Mae la uccise nello scontro che seguì.\n\nStoria\nUn tempo Ueda era sede di redditizie attività di taglio e lavorazione del legname, e i predoni attaccavano il pianeta per impadronirsi dei materiali lavorati. Nel 132 BBY Ueda era entrato a far parte della Repubblica da meno di ottant'anni e quelle attività erano cessate. Quell'anno l'assassina sith Mae-ho Aniseya vi uccise la Maestra Jedi Indara a Point Ueda.", "\n\nStoria\nUn tempo Ueda era sede di redditizie attività di taglio e lavorazione del legname, e i predoni attaccavano il pianeta per impadronirsi dei materiali lavorati. Nel 132 BBY Ueda era entrato a far parte della Repubblica da meno di ottant'anni e quelle attività erano cessate.\n\nNel 132 BBY la Maestra Jedi Indara era di stanza in un villaggio di Ueda. L'assassina sensibile alla Forza Mae Aniseya la rintracciò in un locale e la sfidò, attaccando diversi avventori finché Indara non intervenne per fermarla; Mae la uccise nello scontro che seguì.", None, None),
    ("Durante l'Alta Repubblica l'esploratrice Lene Kostana e il Maestro Jedi Sifo-Dyas si recarono su Rishi", "Durante l'era della Repubblica la Maestra Jedi Lene Kostana e il suo padawan Sifo-Dyas si recarono su Rishi", None, None),
    ('con i comandanti Cody e Rex', 'con il comandante Cody e il capitano Rex', None, None),
    ("nella parte dei Nuovl'Orlo Esterno", "nella parte dei Nuovi Territori dell'Orlo Esterno", None, None),
    ('Yarrum era un corpo del sistema Tenoo', 'Yarrum era un pianeta del sistema Tenoo', None, None),
    ('con Star Destroyer in orbita', 'con almeno uno Star Destroyer in orbita', None, None),
    ('ne scrisse nel suo diario, pubblicato dopo il 35 ABY.', 'ne scrisse nel suo diario, pubblicato non prima del 35 ABY.', None, None),
    ('allevavano i kirruk', 'dipendevano dai kirruk nativi', None, None),
    ('la giornalista Kitrin Braves', "l'autrice Kitrin Braves", None, None),
    ('Outland Regional Security Force', 'Outland Regions Security Force', None, None),
    ('Dopo Endor la pirata Eleodie Maracavanya, con il Super Star Destroyer Annihilator, divenne la «regina pirata dello Spazio Selvaggio».', 'Dopo Endor Eleodie Maracavanya, a capo di una ciurma di pirati e con il Super Star Destroyer Annihilator, divenne noto come «sovrano pirata dello Spazio Selvaggio».', None, None),
    ('Castell era la patria di Gossam Shu Mai,', 'Castell era la patria della gossam Shu Mai,', None, None),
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
# correzioni solo di italiano (fase G): la traduzione inglese resta valida; si applicano dopo i nomi ufficiali, come in correzioni_dati.py
FATTI = []
for _e in json.load(open(os.path.join(QUI, '..', 'dati_correzioni', 'fatti_it.json'))):
    if _e['tipo'] == 'lingua' and _e['vecchio']:
        FATTI.append((termini_it.applica(_e['vecchio']), termini_it.applica(_e['nuovo'] or ''), None, None))
mem = {}
for f in sorted(glob.glob(os.path.join(QUI, 'glossario', '*_en.json'))) + sorted(glob.glob(os.path.join(QUI, 'memoria', '*.json'))):
    if f.endswith('zz_ponte.json'): continue
    for x in json.load(open(f)):
        if isinstance(x, dict) and x.get('it') is not None and x.get('en') is not None and not x.get('skip'): mem.setdefault(x['it'], x['en'])
out = []
# le correzioni si applicano in sequenza alla stessa frase (come in correzioni_dati.py): si compongono
for it, en in mem.items():
    nit, nen = it, en
    for a, b, ea, eb in PONTE:
        if a in nit:
            nit = nit.replace(a, b)
            if eb is not None and ea is None: nen = eb            # frase intera nuova
            elif ea is not None: nen = nen.replace(ea, eb)        # se il revisore l'ha gia' cambiata, resta com'e'
    nit = termini_it.applica(nit)   # nomi italiani ufficiali: l'inglese non cambia
    # le correzioni dei fatti valgono per una sola scheda: la stessa frase altrove può restare com'è, quindi servono tutte e due le forme
    varianti = [nit]
    for a, b, ea, eb in FATTI:
        if a in nit: nit = nit.replace(a, b)
    varianti.append(nit)
    for v in dict.fromkeys(varianti):
        if v != it and v not in mem: out.append({'it': v, 'en': nen})
json.dump(out, open(os.path.join(QUI, 'memoria', 'zz_ponte.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'frasi corrette collegate alla traduzione')
