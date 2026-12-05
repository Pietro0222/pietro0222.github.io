# HOLOMAP — English translation of the map data (Phase D)

HOLOMAP is an Italian fan-made interactive Star Wars galaxy map (cambusadelfalcon.it/holomap/). We are building an English edition. You translate the Italian data texts into English.

## Rules (owner's choices — follow strictly)
1. **Official English Star Wars names, exactly as Wookieepedia (starwars.fandom.com) writes them.** Most proper names in the data are already English (Kashyyyk, Durkteel Loop, Western Reaches): keep them unchanged. Italian renderings of official names must go back to the official English name (e.g. «Morte Nera» → Death Star, «Ribelli» → Rebels/Rebel Alliance as appropriate, «Guerre dei Cloni» → Clone Wars, «Nuova Repubblica» → New Republic).
2. **Use the glossary**: `scripts/i18n/fase_d/glossario.tsv` (Italian<TAB>English, ~1,500 entries: regions, sectors, routes, object types, card labels, era lines, events, interface). Whenever an Italian term of the glossary appears, use its English form. Fixed choices: «Orlo Esterno/Intermedio/Interno» → Outer Rim / Mid Rim / Inner Rim; «non catalogato/a» → Uncatalogued (capitalised when it starts a name: «Luna non catalogata» → Uncatalogued moon); «Regioni Ignote» → Unknown Regions; «Spazio Selvaggio» → Wild Space; «Nucleo» → Core / Core Worlds; «Iperrotta X–Y» → X–Y hyperlane.
3. **Species, creatures, plants, vehicles, organisations, people**: use the Wookieepedia English name (e.g. «Medusa doshian» → the Wookieepedia name of that creature). If you are unsure, look it up: Wookieepedia API `https://starwars.fandom.com/api.php?action=query&list=search&srsearch=...&format=json` or web search. Never invent; if no official name exists, translate descriptively.
4. **Numbers**: Italian `12.765 km` = twelve thousand → English `12,765 km`; Italian decimals `1,5` → `1.5`. Dates `BBY/ABY` stay exactly as they are; en dashes stay en dashes.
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
- «Lune di X» → `Moons of X`; «Lune non catalogate» → `Uncatalogued moons`; «Luna di X» → `Moon of X`.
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
