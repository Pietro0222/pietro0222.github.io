# HOLOMAP — English translation of the map data (Phase D)

HOLOMAP is an Italian fan-made interactive Star Wars galaxy map (cambusadelfalcon.it/holomap/). We are building an English edition. You translate the Italian data texts into English.

## Rules (owner's choices — follow strictly)
1. **Official English Star Wars names, exactly as Wookieepedia (starwars.fandom.com) writes them.** Most proper names in the data are already English (Kashyyyk, Durkteel Loop, Western Reaches): keep them unchanged. Italian renderings of official names must go back to the official English name (e.g. «Morte Nera» → Death Star, «Ribelli» → Rebels/Rebel Alliance as appropriate, «Guerre dei Cloni» → Clone Wars, «Nuova Repubblica» → New Republic).
2. **Use the glossary**: `scripts/i18n/fase_d/glossario.tsv` (Italian<TAB>English, ~1,500 entries: regions, sectors, routes, object types, card labels, era lines, events, interface). Whenever an Italian term of the glossary appears, use its English form. Fixed choices: «Orlo Esterno/Intermedio/Interno» → Outer Rim / Mid Rim / Inner Rim; «non catalogato/a» → Uncatalogued (capitalised when it starts a name: «Luna non catalogata» → Uncatalogued moon); «Regioni Ignote» → Unknown Regions; «Spazio Selvaggio» → Wild Space; «Nucleo» → Core / Core Worlds; «Iperrotta X–Y» → X–Y hyperlane.
3. **Species, creatures, plants, vehicles, organisations, people**: use the Wookieepedia English name (e.g. «Medusa doshian» → the Wookieepedia name of that creature). If you are unsure, look it up: Wookieepedia API `https://starwars.fandom.com/api.php?action=query&list=search&srsearch=...&format=json` or web search. Never invent; if no official name exists, translate descriptively.
4. **Numbers**: Italian `12.765 km` or `12 765 km` = twelve thousand → English `12,765 km`; Italian decimals `1,5` → `1.5`. Dates `BBY/ABY` stay exactly as they are; en dashes stay en dashes.
5. **Style**: natural, encyclopaedic English (like Wookieepedia), past tense where the Italian uses the past. Keep capitalisation conventions of English Wookieepedia (e.g. «Pianeta» kind → Planet, list values like «Foreste, Giungle» → Forests, Jungles). Keep the same punctuation and list separators (`, ` `; ` ` — `), the same paragraph breaks (`\n\n`) and line breaks, and the same heading lines inside long texts.
6. Translate the meaning; do not add or remove information. Italian guillemets «…» become English double quotes “…”.
7. If the value is a proper name or already English, output it unchanged.
8. No Italian may remain except genuine proper names.

## Your files
Input: a batch file `scripts/i18n/fase_d/lotti/<name>.json` — a list of `{id, it, n, chiavi, etichette, dove, file}`.
- `chiavi`: which data field the text comes from (`name` = object name, `kind`/`tipo` = object type, `desc` = description, `astro`/`fisiche`/`sociali` = card rows, `x` = event description, `e` = outcome, `lore` = route description…).
- `etichette`: for card rows, the row label the value belongs to (e.g. «Clima», «Terreno», «Specie native»).
- `dove`: system ids where it occurs (useful to look up the Wookieepedia article).

Output: `scripts/i18n/fase_d/lotti/<name>_en.json` — a JSON list with **one entry per input entry, same order**: `{"id": ..., "it": <copied unchanged>, "en": <English>, "dubbio": <optional short note, only when you are not sure>}`.
Write the output with a Python script (json.dump, ensure_ascii=False). Work in chunks and save progress so nothing is lost. At the end run `python3 scripts/i18n/fase_d/controlla.py <name>` and fix every problem it reports, then report: count, number of `dubbio` entries and the main doubts.

## Fixed patterns (the map's code depends on them — follow exactly)
- «Lune di X» → `Moons of X`; «Lune non catalogate» → `Uncatalogued moons`. «Luna di X»: the Wookieepedia title when one exists (usually `X's moon`, e.g. Balmorra's moon, Rishi Moon), otherwise `Moon of X`.
- Numbers of moons written in words stay in words: «tre lune» → `three moons` (two…eight).
- «(aspetto stimato)» / «aspetto stimato» → `(estimated appearance)` / `estimated appearance`.
- «relitto/relitti» → `wreck/wrecks` (e.g. «Campo di relitti» → Wreckage field).
- «Iperrotta X–Y» / «Collegamento X–Y» (unnamed link) → `X–Y hyperlane`.
- Object kinds: «Pianeta minore» → Minor planet; «Stazione spaziale» → Space station; «Oggetto astronomico» → Astronomical object.

## Long texts (batches `lunghe_NN`)
- Descriptions of systems, planets, moons, routes and events, often several paragraphs. Keep every paragraph break (`\n\n`) and every line break. Some descriptions contain short heading lines (e.g. «L'era della Repubblica» on its own line, followed by a paragraph): translate the heading, keep it on its own line, no final period.
- Era and conflict names: Alta Repubblica → High Republic; Guerre dei Cloni → Clone Wars; guerra civile galattica → Galactic Civil War; guerra fredda (29–34 ABY) → Cold War; Impero Galattico → Galactic Empire; Alleanza Ribelle → Rebel Alliance; Confederazione dei Sistemi Indipendenti → Confederacy of Independent Systems; Primo Ordine → First Order; Resistenza → Resistance; Sith Eterni → Sith Eternal; «Griglia Galattica Standard» → Standard Galactic Grid; «quadrante P-17» → grid square P-17.
- Names of characters, ships, organisations, events, works: the official Wookieepedia English name (look it up when the Italian is a translation, e.g. «Morte Nera» → Death Star, «Base Starkiller» → Starkiller Base).
- Output size: these batches are large (~110,000 characters). Translate in chunks of ~40–60 entries and append to the output file as you go (load, extend, dump), so progress is never lost. Check `controlla.py` at the end and fix everything it reports (false alarms on proper names can be left, explain them in the report).

## Shared decisions (from earlier batches — use them the same way)
- Opening sentence: «Il sistema X era un sistema stellare del settore Y, nell'Orlo Esterno e nei Western Reaches» → "The X system was a star system in the Y sector of the Outer Rim and the Western Reaches".
- «nel quadrante N-16 della Griglia Galattica Standard» → "in grid square N-16 of the Standard Galactic Grid"; «alle coordinate O-8» → "at coordinates O-8".
- «omonimo» → "of the same name"; «Mondi del Nucleo» → Core Worlds; «nella Slice» → "in the Slice".
- «la rotta iperspaziale Rotta di Houche» → "the Houche Run" (no doubled words; never add "hyperspace route" after a name ending in Run/Route).
- Ranks/organisations: Maestro Jedi → Jedi Master; Cavaliere Jedi → Jedi Knight; Gran Moff → Grand Moff; Ufficio di Sicurezza Imperiale → Imperial Security Bureau; Marina Imperiale → Imperial Navy; Grande Purga Jedi → Great Jedi Purge; 501ª Legione → 501st Legion; Alleanza per la Restaurazione della Repubblica → Alliance to Restore the Republic; Muro Tempesta → Stormwall; Occhio dei Nihil → Eye of the Nihil; Sorella della Notte → Nightsister; gare di sgusci → podracing.
- Species: Wookieepedia forms; creatures in lowercase plurals as Wookieepedia does (dianogas, tench doves).
- "era" lowercase in running text: "the Imperial era", "the High Republic era", "the New Republic era".
- «combattente della Resistenza» for someone in the Imperial era (before 34 ABY): "resistance fighter" in lowercase; "Resistance" capitalised only for Leia's Resistance (Cold War / First Order–Resistance war).
- Guillemets «…» → curly quotes “…”, punctuation inside.
- American spelling (defense, organized, center, armor, gray).
- Outcomes: «Vittoria della Repubblica / dei Nihil / ribelle / imperiale / della Nuova Repubblica» → "Republic victory" / "Nihil victory" / "Rebel victory" / "Imperial victory" / "New Republic victory".
- Clone units: ordinal + official unit name (212th Attack Battalion, 501st Legion, 442nd Siege Battalion, 91st Mobile Reconnaissance Corps); squadrons "X Squadron".
- Recurring names: Assedi dell'Orlo Esterno → Outer Rim Sieges; Crisi Separatista → Separatist Crisis; Tecno Unione → Techno Union; Clan Bancario → Banking Clan; Inquisitorio → Inquisitorius; Partigiani → Partisans; Concordanza Galattica → Galactic Concordance; Accoliti dell'Oltre → Acolytes of the Beyond; Sorelle della Notte → Nightsisters; Predoni Tusken → Tusken Raiders; Mondo tra i Mondi → World Between Worlds; Senza Nome → Nameless; Sentiero della Mano Aperta → Path of the Open Hand; Fiera della Repubblica → Republic Fair; Guerra Eterna → Forever War.
- Species in «Specie presenti»/population rows: singular as in Wookieepedia infoboxes («Nautolani» → Nautolan; «58% umani» → 58% Human). «Mondi del Nucleo» → Core Worlds; «Settori di Coda» → Trailing Sectors; «corpo celeste terrestre» → terrestrial celestial body; «Storia» heading → History; «Percorso stimato» → Estimated route; «Non catalogato.» → Uncatalogued.
- If the Italian source itself looks wrong (e.g. a moon called «Pianeta non catalogato»), translate faithfully, mark `dubbio` and describe the source error: the coordinator fixes the Italian data.
- Spelling must be American everywhere, also in event texts (realized, defenses, maneuver, unauthorized).
- More names: Residuo Imperiale → Imperial Remnant; Cataclisma Hosniano → Hosnian Cataclysm; Alba Cremisi → Crimson Dawn; Sole Nero → Black Sun; Ascendenza Chiss → Chiss Ascendancy; Spada Oscura → Darksaber; Armaiola → the Armorer; coassio → coaxium; Resistenza dei cloni → Clone Underground; Giorno della Vita → Life Day.
- Card rows (values from Wookieepedia infoboxes): species SINGULAR («Umani» → Human); Gelido → Frigid; Savane → Savannas; Medicinali → Medicine; Grano → Grain; Catene montuose → Mountain ranges; Caldo e umido → Warm and humid; Canyon → Canyons; Montagne innevate → Snowcapped mountains. When a value lists the same thing twice (English + Italian form), keep one.

## The English originals (IMPORTANT — owner's note)
The Italian texts are translations/paraphrases of English Wookieepedia articles. So for every entry, look at the English source first:
- `scripts/i18n/fase_d/fonti.json` maps each system/route id (the `dove` field of an entry) to the Wookieepedia article titles its texts came from; for era events the article slug is the `u` field in holomap/data/eras.json.
- Fetch the English article text (e.g. `curl -s "https://starwars.fandom.com/api.php?action=parse&page=<Title>&prop=wikitext&format=json"` or `action=query&prop=extracts&explaintext=1&titles=<Title>`; cache what you download).
- Use the original's names, terms and phrasing wherever the Italian says the same thing — the English edition should read like the source. But the content must match the Italian: do not add facts the Italian left out, do not drop facts it has. Where the Italian differs from the article (shortened, merged, updated), follow the Italian.
- «droide stratega» → tactical droid; «204° stormo / 204ª ala caccia imperiale» → 204th Imperial Fighter Wing (short: "the 204th Wing"); «ammiraglio/ammiraglia» → Admiral (never Fleet/Grand Admiral unless the Italian says so); «Insurrezione» (Anoat, Iron Blockade) → the Uprising; «squadroni X e Y» → "X and Y Squadrons"; «Centro Galattico» → Galactic Centre (canon article title).
- «senatore anziano» as a title → Senior Senator; species plurals as Wookieepedia (Nothoiins, Vumans; Togruta unchanged); a named route after «Iperrotta» (e.g. Trax Tube) → "the Trax Tube hyperspace route" (hyperlane only for unnamed X–Y links); «Lune di X» → "Moons of X" also in running text; «schiavisti» → enslavers; «Esito sconosciuto» → "Outcome unknown".
- «gotra di Fett» → Fett gotra ("Fett gotra victory"); «Figli del Sentiero» → Children of the Path; species words in running text lowercase ("humans"); "toward"/"afterward", never "towards"; Italian species plurals → Wookieepedia plural/demonym (Oruans, Grizmallti, Wroonians, Troglofs); a species word before a personal name (navigatore talortai Udi Dis) → "the Talortai navigator Udi Dis".
- «Operazione Counterstrike» → Operation: Counterstrike; characters who are they/them on Wookieepedia (the Smuggler, Tryphon Leo) → they/their; «Entro il N BBY» → past perfect ("By 21 ABY … had …"); Italian hearsay conditional («avrebbe procurato», «sarebbe stato») → "reportedly / was said to", never "would"; food and item names with Wookieepedia capitalisation (Cardekkia cheese, Panshan blossom).
- Section headings in descriptions: Storia → History, Descrizione → Description, Abitanti → Inhabitants. «Petizione dei 2000» → Petition of 2,000; «Fonderia della Confederazione» → Foundry of the Confederacy; «Anziani del Sentiero» → Elders of the Path; «combattente per la libertà» → freedom fighter; «bacini di carenaggio» → drydocks; «chiave universale» → skeleton key.
- «super-rotta iperspaziale» → super-hyperroute (Wookieepedia word); «Operazione Cinder/Cenere» → Operation: Cinder; «Epurazione» → the Purge; «Esercito Imperiale» → Imperial Army; numbered squadrons as the source writes them ("Squadron Five").
- Any unnamed X–Y link (Italian «Iperrotta X–Y», «rotta iperspaziale X–Y», «rotta X–Y») whose Wookieepedia title is "X–Y hyperlane" → "the X–Y hyperlane".
- If the Italian contains an editorial note or a fact the English source contradicts, translate faithfully and mark `dubbio` (translators) / propose the corrected English as "errore" and state the matching Italian fix in "motivo" (reviewers): the coordinator fixes both.
- Species words in running text are lowercase ("a human", "human-inhabited"), even when the Italian capitalises «Umani».
- A route whose official name already ends in Route/Run/Trade Route: "the Triellus Trade Route" — never add "hyperspace route" after it.
- A moon whose official name contains "Moon": "around which Markez Moon orbited", not "the moon Markez Moon".
- «Fiera di Valo» → the Republic Fair on Valo; «pozzo gravitazionale» → gravity sink (Wookieepedia).
- «Consiglio Separatista / Consiglio Esecutivo Separatista» → Executive Separatist Council; «Regione di Kashyyyk» → Kashyyyk Region (capital R); characters whose gender Wookieepedia does not state: no his/her ("the Jedi's lightsaber"); "Star Cruiser Halcyon", "MC75 Star Cruiser X"; «Campi coltivati» → Crop fields (infobox wording).
- Generic titles lowercase as Wookieepedia writes them (purse world, trade monarch, whale-ships); objects the glossary translates descriptively keep that form in running text («Stazione Adelphi» → New Republic staging outpost); short card descriptions start with an article ("A planet…", "An asteroid…"); always "High Republic era".
- A route after «Iperrotta/rotta» with no canon Wookieepedia title stays bare as in the Italian ("Bronsoon–Maridun"). The "reportedly" rule is for hearsay only: a conditional that states a character's prediction may stay "would". After «che» check which noun it attaches to: English "which" must not change the reference.
- Lowercase species rule covers "human(s)" only; species Wookieepedia capitalises stay capitalised (Rodians, Nikto, Kyuzo). Described unnamed links («la rotta che collegava X a Y») → "the X–Y hyperlane" when Wookieepedia has that article. Short card texts: "A planet…", "The homeworld of…", "The site of…", "A planet of the X system around which…".
- Regions/clusters that are not sectors take no "sector": "in Chiss Space", "in the Minos Cluster", "in the Pacanth Reach". Descriptive unnamed links → "the hyperlane between the X and Y systems". Only "human(s)" and creatures are lowercase; sentient species stay capitalised (Trandoshan, Clawdite). Population rows: "% Other" with capital O (infobox style).
- A counterfactual or future-in-the-past conditional stays "would" («l'avrebbe portata» → "would have taken"); only hearsay becomes "reportedly". Infobox values are copied exactly as Wookieepedia writes them. Regions and sectors of a system always follow the Italian (the map's own placement), even when an article differs.
