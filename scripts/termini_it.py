"""Nomi italiani ufficiali nei testi di HOLOMAP (fase G, 5/12/2026).
Fonti: edizioni italiane Panini, Mondadori e Multiplayer citate da starwarslibricomics.it, doppiaggio, e le decisioni di Pietro
prese per le Cronache della Galassia. L'elenco dei casi incerti è nel documento di progetto «Traduzioni HOLOMAP da decidere».
Usato da scripts/correzioni_dati.py (dati italiani) e da scripts/i18n/ponte.py (la traduzione inglese resta collegata).
Ogni voce: (espressione regolare, sostituzione). Si applicano in ordine a ogni testo."""
import re

COLORI = {'Green': 'Verde', 'Gold': 'Oro', 'Black': 'Nera', 'Red': 'Rossa', 'Blue': 'Blu', 'Grey': 'Grigia', 'Gray': 'Grigia'}
COLORI_IT = {'Rosso': 'Rossa', 'Nero': 'Nera', 'Bianco': 'Bianca', 'Giallo': 'Gialla', 'Grigio': 'Grigia'}
# articolo davanti a un nome maschile → davanti a un nome femminile
ART_F = {'lo': 'la', 'Lo': 'La', 'il': 'la', 'Il': 'La', 'dello': 'della', 'del': 'della', 'allo': 'alla', 'al': 'alla',
         'nello': 'nella', 'nel': 'nella', 'dallo': 'dalla', 'dal': 'dalla', 'sullo': 'sulla', 'sul': 'sulla',
         "l'": 'la ', "L'": 'La ', "dell'": 'della ', "all'": 'alla ', "nell'": 'nella ', "dall'": 'dalla ', "sull'": 'sulla '}
# articolo davanti a vocale (elisione) → davanti a consonante, maschile
ART_M = {"l'": 'il ', "L'": 'Il ', "dell'": 'del ', "all'": 'al ', "nell'": 'nel ', "dall'": 'dal ', "sull'": 'sul ',
         'lo': 'il', 'Lo': 'Il', 'dello': 'del', 'allo': 'al', 'nello': 'nel', 'dallo': 'dal', 'sullo': 'sul'}
# articolo → femminile davanti a vocale (elisione)
ART_FV = {'lo': "l'", 'Lo': "L'", 'il': "l'", 'Il': "L'", 'la': "l'", 'La': "L'", 'dello': "dell'", 'del': "dell'", 'della': "dell'",
          'allo': "all'", 'al': "all'", 'alla': "all'", 'nello': "nell'", 'nel': "nell'", 'nella': "nell'", 'dallo': "dall'", 'dal': "dall'",
          'dalla': "dall'", 'sullo': "sull'", 'sul': "sull'", 'sulla': "sull'"}
ART_ELI = {'il': "l'", 'Il': "L'", 'al': "all'", 'del': "dell'", 'dal': "dall'", 'nel': "nell'", 'sul': "sull'"}

def _art(art, tab):
    """articolo trovato (es. «lo », «dell'») → articolo dalla tabella, con lo spazio giusto dopo"""
    if not art: return ''
    k = art.strip()
    a = tab.get(k, k + ('' if k.endswith("'") or k.endswith('’') else ' '))
    return a if a.endswith(' ') or a.endswith("'") else a + ' '

def _sq_it(m):   # «lo Squadrone Rosso» → «la Squadriglia Rossa»
    return _art(m.group(1), ART_F) + 'Squadriglia ' + COLORI_IT.get(m.group(2), m.group(2))

def _sq_en(m):   # «dell'Ace Squadron» → «della Squadriglia Ace»
    return _art(m.group(1), ART_F) + 'Squadriglia ' + COLORI.get(m.group(2), m.group(2))

def _f(nuovo):    # nome femminile che inizia per consonante
    return lambda m: _art(m.group(1), ART_F) + nuovo

def _fv(nuovo):   # nome femminile che inizia per vocale
    return lambda m: _art(m.group(1), ART_FV) + nuovo

def _m(nuovo):    # nome maschile che inizia per consonante (dopo un articolo eliso)
    return lambda m: _art(m.group(1), ART_M) + nuovo

A = r"((?:\b(?:lo|Lo|il|Il|la|La|dello|del|della|allo|al|alla|nello|nel|nella|dallo|dal|dalla|sullo|sul|sulla)\s)|(?:\b(?:[lL]|dell|all|nell|dall|sull)['’]))?"

TERMINI = [
    (r'\bOperazione Cinder\b', 'Operazione Cenere'),
    (r'\bdel Red e del (Green|Gold) Squadron\b', lambda m: 'delle squadriglie Rossa e ' + COLORI[m.group(1)]),
    (r'\bdel Red e della Squadriglia (Verde|Oro)\b', r'delle squadriglie Rossa e \1'),
    (r'\bCrimson Dawn\b', 'Alba Cremisi'),
    # squadriglie di caccia (Panini: Squadriglia Rogue, Nera, Phoenix, Oro…); lo Squadrone della Morte è una flotta e resta
    (A + r"Squadrone (?!della Morte)([A-Z][\w']*)", _sq_it),
    (A + r"\b(?!Alphabet\b|Death\b)([A-Z][a-z]+) Squadron\b(?!s)", _sq_en),
    (r"\bAccolit([oi]) dell['’]Oltre\b", r"Accolit\1 dell'Aldilà"),
    (r'\bBase Eco\b', 'Base Echo'),
    (A + r'Starkiller Base\b', _f('Base Starkiller')),
    (A + r'Bounty Hunters Guild\b(?! Social)', _f('Gilda dei Cacciatori di Taglie')),
    (r'\bDeath Watch\b', 'Ronda della Morte'),
    (r'\bGrande Epurazione Jedi\b', 'Grande Purga Jedi'),
    (r'\bGrande Epurazione\b', 'Grande Purga'),
    (r'\bGrande Purga dei Jedi\b', 'Grande Purga Jedi'),
    (r'\b(il|al|del|dal|nel|Il) Consiglio Supremo\b', lambda m: ART_ELI[m.group(1)] + 'Alto Consiglio'),
    (r'\bConsiglio Supremo Jedi\b', 'Alto Consiglio Jedi'),
    (r'\b(il|al|del|dal|nel|sul|Il) Medio Orlo\b', lambda m: ART_ELI[m.group(1)] + 'Orlo Intermedio'),
    (r'\bMedio Orlo\b', 'Orlo Intermedio'),
    (r'\bGilda del Commercio\b', 'Gilda Commerciale'),
    (A + r'Commerce Guild\b(?! hub)', _f('Gilda Commerciale')),
    (r'\bRotta Commerciale Rimma\b', 'Rotta Commerciale di Rimma'),
    (r'\bRotta Commerciale Triellus\b', 'Rotta Commerciale di Triellus'),      # L'erede dei Jedi, Multiplayer Edizioni
    (r'\bRotta della Spezia di Llanic\b', 'Rotta delle Spezie di Llanic'),     # idem
    (r'\bRotta Nexus\b', 'Rotta di Nexus'),
    (r'\bTempio del Kyber\b', 'Tempio dei Kyber'),
    (r'\bCittà Santa\b', 'Città Sacra'),
    (r'\bSettori di Coda\b', 'Trailing Sectors'),
    (r'\bCorridor([ei]) della Tempesta\b', 'Tempest Runner'),
    (r'\bMuro Tempesta\b', 'Murotempesta'),
    (A + r'Stormwall\b', _m('Murotempesta')),
    (r"\b((?:[lL]|dell|all|nell|dall|sull)['’])Ascendancy\b", r'\1Ascendenza'),
    (r'\bClan Bancario InterGalattico\b', 'Clan Bancario Intergalattico'),
    (A + r'InterGalactic Banking Clan\b', _m('Clan Bancario Intergalattico')),
    (r"\bGrande Disastro dell['’]Iperspazio\b", 'Grande Disastro Iperspaziale'),
    (r'\bFlotta Espansionistica\b', 'Flotta di Difesa Espansionistica'),
    (r'\bImperial Security Bureau\b', 'Ufficio di Sicurezza Imperiale'),
    (A + r'Twilight Company\b', _f('Compagnia Twilight')),
    (A + r'Inferno Squad\b', _f('Squadra Inferno')),
    (r'\bPartisans?\b', 'Partigiani'),
    (r'\bInquisitorius\b', 'Inquisitorio'),
    (A + r'Tarkin Initiative\b', _fv('Iniziativa Tarkin')),
    (A + r'Iron Blockade\b', _m('Blocco di Ferro')),
    (A + r'Schism Imperial\b', _m('Scisma Imperiale')),
    (r'\b(dello|lo) Schism\b', lambda m: {'dello': 'dello', 'lo': 'lo'}[m.group(1)] + ' Scisma'),
    (r'\bWhite Worms\b', 'Vermi Bianchi'),
    (r'\b(?:Valo )?Republic Fair\b', 'Fiera della Repubblica'),
    (r'\bFiera di Valo\b', 'Fiera della Repubblica su Valo'),
    (r'\b61st Mobile Infantry\b', '61ª Fanteria Mobile'),
    (r'\bUnione Tecnocratica\b', 'Tecno Unione'),
    (r'\bVerga delle Stagioni\b', 'Scettro delle Stagioni'),
    (r'\b(dello|lo) Hutt Clan\b', lambda m: {'dello': 'del', 'lo': 'il'}[m.group(1)] + ' Clan Hutt'),
    (A + r'Royal Imperial Academy\b', _fv('Accademia Reale Imperiale')),
    # 204° Stormo (Alphabet Squadron, Multiplayer Edizioni)
    (r'\b(la|della|nella|alla|dalla|sulla) 204ª Ala Caccia Imperiale\b',
     lambda m: {'la': 'il', 'della': 'del', 'nella': 'nel', 'alla': 'al', 'dalla': 'dal', 'sulla': 'sul'}[m.group(1)] + ' 204° Stormo Caccia Imperiale'),
    (r'\b204ª Ala Caccia Imperiale\b', '204° Stormo Caccia Imperiale'),
    (r'\bAla Caccia Imperiale\b', 'Stormo Caccia Imperiale'),
]

# uniformità interna: lo stesso nome scritto in due modi nella mappa → la forma italiana già prevalente (o ufficiale)
TERMINI += [
    (A + r'Guavian Death Gang\b', _f('Banda della Morte Guavian')),
    (r'\bBasic Standard Galattico\b', 'Basic Galattico Standard'),
    (r'\b(la|La) Death Squadron\b', r'\1 Squadrone della Morte'.replace(r'\1 ', 'lo ') if False else 'lo Squadrone della Morte'),
    (r'\bDeath Squadron\b', 'Squadrone della Morte'),
    (r'\bForza Clone 99\b', 'Clone Force 99'),
    (r'\b(nella|della|alla|la) Occlusion Zone\b', lambda m: m.group(1) + ' Zona di Occlusione'),
    (r"\bEye dei Nihil\b", 'Occhio dei Nihil'),
    (A + r'Great Hyperspace Disaster\b', _m('Grande Disastro Iperspaziale')),
    (A + r'Galactic Frontier\b', _f('Frontiera Galattica')),
    (r'\bStella Brillante\b', 'Stella Luminosa'),
    (r'\bTunnel Shaltin\b', 'Tunnel di Shaltin'),
    (r'\bNebulosa Kijimi\b', 'Nebulosa di Kijimi'),
    (r'\bMaestri della Tecnologia\b', 'Maestri della Tecnica'),
    (r'\bIper-Comunicazioni\b', 'Ipercomunicazioni'),
    (r'\bTorre Adamite\b', 'Torre Adamita'),
    (r'\bProject Celestial Power\b', 'Progetto Celestial Power'),
    (r"\bFratellanza del Filo e dell'Osso\b", "Confraternita del Filo e dell'Osso"),
    (r'\bEmergenze del Grande Disastro\b', 'Emersioni del Grande Disastro'),
    (r'\bEmergenze seguite\b', 'Emersioni seguite'),
    (r'\bEmergenze del 232 BBY\b', 'Emersioni del 232 BBY'),
    (r'\bSpice Runners of Kijimi\b', 'Spice Runners di Kijimi'),
    (A + r'Llanic Spice Run\b', _f('Rotta delle Spezie di Llanic')),
    (r'\bYaga Minor Ubiqtorate Base\b', "Base dell'Ubiqtorato di Yaga Minor"),
    (r'\bdello Space Ministry della Nuova Repubblica\b', 'del Ministero dello Spazio della Nuova Repubblica'),
    (r'\bIl Risveglio della Forza Novelization\b', 'Il risveglio della Forza (romanzo)'),
    (r'\bNew Republic Security Bureau\b', 'Ufficio di Sicurezza della Nuova Repubblica'),
    (r'\b(dei|ai|nei|i) Sith Worlds\b', lambda m: m.group(1) + ' Mondi Sith'),
    (r"\bNebulosa dell'Uncino\b", 'Nebulosa Hook'),
    (r'\b(nel|il|del|al) Grande Javin\b', lambda m: m.group(1) + ' Greater Javin'),
    (r'\bGuglie Specchio di Ivexia\b', 'Mirror-Spires di Ivexia'),
    (r'\bClan (?:Indomito|Inviolato)\b', 'Unbroken Clan'),
    (r'\bdegli Adelphi Rangers\b', 'dei Ranger di Adelphi'),
    (r"\bdall'Hutt Cartel\b", 'dal Clan Hutt'),
    (r'\b(dal|il|del|al) Cartello Hutt\b', lambda m: m.group(1) + ' Clan Hutt'),
    (r'\bCartello Hutt\b', 'Clan Hutt'),
]

# il 204° Stormo è maschile: accordi rimasti dal femminile «Ala»; squadriglie numerate in inglese
_MASC = {'rimasta': 'rimasto', 'fortificata': 'fortificato', 'inseguita': 'inseguito', 'impegnata': 'impegnato', 'inviata': 'inviato',
         'ostacolata': 'ostacolato', 'schierata': 'schierato', 'stanziata': 'stanziato', 'costretta': 'costretto', 'sconfitta': 'sconfitto'}
TERMINI += [
    (r'(204° Stormo Caccia Imperiale[^.;]{0,60}?)\b(' + '|'.join(_MASC) + r')\b', lambda m: m.group(1) + _MASC[m.group(2)]),
    (r'\b(' + '|'.join(_MASC) + r')( il 204° Stormo)', lambda m: _MASC[m.group(1)] + m.group(2)),
    (r'\bLa 204° Stormo\b', 'Il 204° Stormo'), (r'\bla 204° Stormo\b', 'il 204° Stormo'),
    (A + r'Squadron (Four|Five|One|Two|Three|Six)\b', lambda m: _art(m.group(1), ART_F) + 'Squadriglia ' + {'One': 'Uno', 'Two': 'Due', 'Three': 'Tre', 'Four': 'Quattro', 'Five': 'Cinque', 'Six': 'Sei'}[m.group(2)]),
]

_C = [(re.compile(a), b) for a, b in TERMINI]

def applica(t):
    for rx, b in _C:
        t = rx.sub(b, t)
    return t
