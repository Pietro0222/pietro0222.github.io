#!/usr/bin/env node
/* Run this after every change to the Cronache (cronache/):

     node scripts/aggiorna_cronache.mjs

   1. checks the chapters: unknown places, unknown notes, chapters without text, duplicated entries, wrong nesting of tags;
   2. rebuilds the data derived from the texts:
        cronache/js/dati/indici.js    index of names and index of places
        cronache/js/dati/ricerca.js   places and notes used by the search box
   3. refreshes the ?v= versions in cronache/index.html, so browsers never mix old and new files.

   With --controlla it writes nothing and exits with an error if something is wrong or out of date.
   No dependencies: Node is enough. Running it twice changes nothing. */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const DIR = join(dirname(dirname(fileURLToPath(import.meta.url))), 'cronache');
const CHECK_ONLY = process.argv.includes('--controlla');
const read = name => readFileSync(join(DIR, name), 'utf8');

/* ---------- editorial choices for the index of names ---------- */

// Notes that are not people: they stay out of the index of names.
const NOT_PEOPLE = new Set([
  "21° Corpo Nova", "AT-AT", "AT-ST", "Accademia Reale Imperiale", "Accoliti dell'Oltre", "Acque Viventi",
  "Ala-B", "Ala-X", "Ala-Y", "Alazmec di Winsit", "Alba Cremisi", "Alleanza", "Allineamento Pentastar",
  "Amidaliani", "Archivio Graf", "Ascendenza Chiss", "Astrium", "At Attin", "Avamposto Jedi", "Bakura",
  "Banda Ranc", "Banda Zantarrk", "Base Eco", "Beskar", "Blood Crow", "Bravo Rising", "Brighthome", "COMPNOR",
  "Cacciatori dell'Orlo Esterno", "Camminatori della Mente", "Canto Bight", "Caos", "Carrion Spike",
  "Cellula Phoenix", "Centristi", "Chimaera", "Città delle Nuvole", "Clan Markona", "Coassio", "Codice Jedi",
  "Codici di catena", "Colossus", "Comitato Lealista", "Commissione per la Preservazione del Nuovo Ordine",
  "Compagnia 77", "Compagnia Twilight", "Concordato Galattico", "Confraternita del Filo e dell'Osso",
  "Consiglio Hutt", "Consiglio Ombra", "Consiglio dell'Alleanza", "Consiglio di governo", "Consorzio di Fenril",
  "Conteggio M", "Contingenza", "Corona della Verità", "Costituzione Galattica", "Covata Haxion",
  "Cristallo di memoria", "Custodi", "DAGGER", "Dauntless", "Delegazione dei Duemila", "Destino Nikardun",
  "Devaroniani", "Devastator", "Dianoga", "Dipartimento Giudiziario",
  "Direttiva di condanna per l'ordine pubblico", "Direttorato", "Divisione scientifica avanzata", "Drall",
  "Drengir", "Droid Gotra", "Droidi avvoltoio", "Droidi ronzanti", "Dume", "Evereni", "Ewok", "Executor",
  "Exegol", "Farkiller", "Federazione dei Mercanti", "Figli della Ronda", "Figli di E'ronoh",
  "Flotta dei Cittadini", "Flotta di Difesa Interna", "Fonte del Potere", "Fortezza degli Inquisitori",
  "Fronte di Ghorman", "Gabbia Fermata", "Galaxies Opera House", "Gilda dei Cacciatori di Taglie",
  "Gioielli della Vecchia Repubblica", "Giorno della Richiesta", "Givin", "Gossam", "Gotal", "Grande Forgia",
  "Grande Opera", "Grysk", "Guardiani dei Whills", "Guardie Pretoriane", "Halcyon", "Harbinger", "HoloNet",
  "Hosnian Prime", "ISB", "Iktotchi", "Il forziere di Dooku", "Inquisitori", "Inquisitorius",
  "Intelligence imperiale", "Interdictor", "Invisible Hand", "Kachirho", "Kakran", "Kesh", "Keshiri", "Kilji",
  "Kilji Illumine", "Killik", "Kissai", "Kongo lo Sventratore", "Kwa", "Kyber", "La Duchessa", "Lasat",
  "Lato chiaro", "Legge sul disarmo militare", "Legge sul reclutamento per la difesa",
  "Legislatura degli Apprendisti", "Lommite Limited", "Loth-lupi", "Lylek", "Maelstrom", "MagnaGuard",
  "Mano Nascosta", "Martyrium delle Lacrime Gelate", "Mek-Sha", "Mod", "Moff", "Mon Calamari",
  "Mondo fra i Mondi", "Mondo tra i Mondi", "Monte Tantiss", "Morte Nera", "Muchi", "Mustafariani",
  "Necromancer", "Night Buzzard", "Nihil", "Nodo del lato oscuro", "Noti", "Nove Famiglie regnanti",
  "Nuova Repubblica", "Nuovi Mandaloriani", "Occhio di Sion", "Olocron", "Ordine Finale", "Ordine Melodico",
  "Ordu Aspectu", "Paataatus", "Partigiani", "Pathfinder", "Pau City", "Peridea", "Piazza Palmo",
  "Pietre dell'Eco", "Plateau City", "Poletec", "Polis Massa", "Populisti", "Port Borgo", "Poteri d'emergenza",
  "Pozza della Conoscenza", "Predoni Bedlam", "Primo Ordine", "Primo Senatore", "Profondità", "Profundity",
  "Progetto Celestial Power", "Progetto Harvester", "Progetto Necromancer", "Progetto Resurrection",
  "Progetto Stardust", "Progetto Starhawk", "Progetto Swarm", "Progetto War-Mantle", "Programma di Amnistia",
  "Puntatore sith", "Purrgil", "Pyke", "Rakata", "Ranger", "Ravager", "Razor Crest", "Regina Madre",
  "Regioni Occidentali", "Resistenza", "Ronda della Morte", "Sabbipodi", "Santuario", "Scyre",
  "Segugi della Forza", "Seloniani", "Sentiero Nascosto", "Senza Nome", "Seoulariani", "Settore Corporativo",
  "Sinkhole Station", "Sith Eterni", "Sky-walker", "Sognatori", "Soldati della Purga", "Soldati della morte",
  "Sole Nero", "Sorelle della Notte", "Sottocittà", "Spada Oscura", "Squadrone della Morte", "Ssi-ruuk",
  "Stardust", "Stazione Centerpoint", "Stormtrooper", "Sundari", "Sunspot", "Supercommando imperiali",
  "Supremacy", "Sy Bisti", "TIE Avenger", "TIE Defender", "Tantive IV", "Tarasin", "Tecno Unione", "Theta Black",
  "Thuruht", "Torilide", "Tund", "Ufficio per la Sicurezza Imperiale", "Vaapad", "Vak", "Varactyl", "Vergenza",
  "Vermi Bianchi", "Vermillion", "Viandante", "Wayfinder", "Wayland", "Wayseeker", "Zeffo",
  "Zona di Autocontenimento", "base Starkiller", "beskar", "carbonite", "daimyo", "diade nella Forza",
  "dottrina Tarkin", "drago krayt", "dreadnought", "droidi messaggeri", "droidisti anzellani", "esogorth",
  "guerrieri Amaxine", "il Collettivo", "isola di Ansett", "jawa", "krill", "la Grande Purga", "la Spina",
  "la spada di Skywalker", "midi-chlorian", "mitosauro", "mudhorn", "mynock", "nagai", "oscillatore termico",
  "pirrosi", "progetto Resurrection", "purrgil", "rancor", "rathtar", "rhydonium", "salto iperspaziale",
  "sarlacc", "segnavia", "settore Fenril", "signori della guerra", "simbionti Abersyn", "sindacato Pyke",
  "soldati della notte", "speeder da neve", "terentatek", "testi sacri dei Jedi", "trasmettitore Phylanx Redux",
  "trawak", "trovatello", "vulptice", "wampa", "wayfinder", "zillo", "zixon",
]);

// Two names for the same person: the first is merged into the second.
const MERGE = {
  "Forza Clone 99": "Bad Batch", "Gohl": "Chetachi Gohl", "Caleb Dume": "Kanan Jarrus", "Crash": "Alys Ongwa",
  "Suu": "Suu Lawquane", "Leia": "Leia Organa", "Han": "Han Solo", "Jabba": "Jabba l'Hutt",
  "Ben": "Obi-Wan Kenobi", "Sheev Palpatine": "Palpatine", "Darth Sidious": "Palpatine",
  "Padmé Naberrie": "Padmé Amidala", "Owen e Beru Lars": "Owen Lars", "Burryaga Agaburry": "Burryaga",
  "Wilhuff Tarkin": "Tarkin", "Moff Gideon": "Gideon", "Draven": "Davits Draven", "Gial Ackbar": "Ackbar",
  "Zeb Orrelios": "Garazeb Orrelios", "ISB": "Ufficio per la Sicurezza Imperiale", "sindacato Pyke": "Pyke",
  "COMPNOR": "Commissione per la Preservazione del Nuovo Ordine",
};

// Other ways a person is called in the texts.
const ALIASES = {
  "Bad Batch": ["Forza Clone 99"], "Kanan Jarrus": ["Kanan","Caleb Dume"], "Chetachi Gohl": ["Gohl"],
  "Han Solo": ["Han"], "Leia Organa": ["Leia"], "Palpatine": ["Sidious", "Darth Sidious"],
  "Ufficio per la Sicurezza Imperiale": ["ISB"],
  "Commissione per la Preservazione del Nuovo Ordine": ["COMPNOR"], "Garazeb Orrelios": ["Zeb"],
  "Padmé Amidala": ["Padmé"], "Jabba l'Hutt": ["Jabba"], "Davits Draven": ["Draven"],
};

// Words too common to identify a person on their own.
const COMMON = new Set([
  "Ribelle", "Darth", "Lord", "Gran", "Grande", "Maestro", "Maestra", "Madre", "Padre", "Primo", "Prima",
  "Ordine", "Nuova", "Nuovo", "Consiglio", "Squadrone", "Squadra", "Guardie", "Guardia", "Banda", "Clan",
  "Famiglia", "Forza", "Flotta", "Compagnia", "Gilda", "Legge", "Alleanza", "Sorella", "Fratello", "Signore",
  "Signora", "Cavalieri", "Figli", "Vermi", "Bianchi", "Cremisi", "Alba", "Rosso", "Nero", "Nera", "Oscuro",
  "Oscura", "Eterni", "Eterno", "Sith", "Jedi", "Hutt", "Twilight", "Phoenix", "Rogue", "Inferno", "Spice",
  "Runners", "Nascosta", "Nascosto", "Mano", "Fronte", "Partigiani", "Corellia", "Supremo", "Suprema",
  "Imperiale", "Imperiali", "Repubblica", "Impero", "Senato", "Quattro", "Fondatori", "Despota", "Invincibile",
  "Sventratore", "Collettivo", "Cliente", "Armaiola", "Mentore", "Straniero", "Araldo", "Sudario", "Padre",
  "Gemelli", "Task", "Force", "Squadron", "Alphabet", "Wing", "Shadow", "Lady", "Boss", "Moff", "Re", "Regina",
  "Principe", "Principessa", "Capitano", "Generale", "Ammiraglio", "Conte", "Barone",
]);

// Names that are also ordinary words: listed only where they have a note, never searched in the texts.
const AMBIGUOUS = new Set([
  "Custodi", "Partigiani", "Assi", "Centristi", "Populisti", "Spettri", "Sognatori", "Mod", "Guaritrice",
  "Inquisitori",
]);

/* ---------- reading data and texts ---------- */

const context = vm.createContext({});
const load = (name, constant) =>
  vm.runInContext(`(()=>{${read(name)}\nreturn ${constant}})()`, context, { filename: name });
const CH = load('js/dati/capitoli.js', 'CH');
const PL = load('js/dati/luoghi.js', 'PL');
const NOTE = load('js/dati/note.js', 'NOTE');
const page = read('index.html');
const glossary = new Set(
  Object.keys(vm.runInContext('(' + read('js/02-note-indici.js').match(/const GLOSS=(\{.*?\});\n/s)[1] + ')', context)));

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', nbsp: '\u00a0', apos: "'" };
const decode = t => t.replace(/&(?:#(\d+)|#x([\da-f]+)|(\w+));/gi, (all, dec, hex, name) =>
  dec ? String.fromCodePoint(+dec) : hex ? String.fromCodePoint(parseInt(hex, 16)) : ENTITIES[name] ?? all);
const VOID = new Set(['br', 'img', 'hr', 'wbr', 'input', 'meta', 'link']);
const SKIP = ['note', 'oob', 'src', 'lgsrc', 'pager', 'cidx', 'box', 'meta2', 'map'];
const LEGENDS = ['lgonly', 'lgb', 'lgp', 'lgi'];

const problems = [];

/* Read one chapter: canon text, Legends text, links to places, terms with a note, title. */
function chapter(id, html) {
  const out = { canon: '', legends: '', places: [], terms: [], title: '' };
  const stack = [];
  const inside = classes => stack.some(e => e.classes.some(c => classes.includes(c)));
  for (const [, comment, close, tag, attrs, text] of
    html.matchAll(/(<!--.*?-->)|<(\/?)([a-z][\w-]*)((?:"[^"]*"|'[^']*'|[^>"'])*)>|([^<]+)/gis)) {
    if (comment) continue;
    if (text !== undefined) {
      const top = stack.at(-1);
      if (stack.some(e => e.tag === 'h1')) out.title += decode(text);
      if (!top || !stack.some(e => e.body) || stack.some(e => e.tag === 'aside') || inside(SKIP)) continue;
      if (inside(LEGENDS)) out.legends += ' ' + decode(text);
      else out.canon += ' ' + decode(text);
      continue;
    }
    const name = tag.toLowerCase();
    if (close) {
      if (stack.at(-1)?.tag === name) stack.pop();
      else problems.push(`${id}: unexpected </${name}>, open tags: ${stack.slice(-3).map(e => e.tag).join(' > ')}`);
      continue;
    }
    if (VOID.has(name) || attrs.endsWith('/')) continue;
    const attr = key => attrs.match(new RegExp(`(?:^|\\s)${key}="([^"]*)"`))?.[1];
    const element = { tag: name, classes: (attr('class') ?? '').split(/\s+/), body: attr('data-ch') === id };
    stack.push(element);
    if (!stack.some(e => e.body)) continue;
    if (name === 'a' && element.classes.includes('pl')) out.places.push([attr('data-p'), inside(LEGENDS) ? 1 : 0]);
    if (element.classes.includes('nm')) out.terms.push([attr('data-n'), inside(['lgonly']) ? 1 : 0]);
  }
  if (stack.length) problems.push(`${id}: tags left open: ${stack.map(e => e.tag).join(' > ')}`);
  return out;
}

// In a JavaScript object the second of two equal keys silently hides the first.
for (const name of ['capitoli', 'carte', 'note', 'opere']) {
  const keys = [...read(`js/dati/${name}.js`).matchAll(/^ '([a-z0-9-]+)':/gm)].map(m => m[1]);
  for (const k of new Set(keys.filter((x, i) => keys.indexOf(x) !== i))) problems.push(`${k}: defined twice in js/dati/${name}.js`);
}

const texts = new Map();
for (const [, id, html] of page.matchAll(/<section class="view[^"]*" id="v-([^"]+)"[^>]*>(.*?)<\/section>/gs)) {
  if (html.includes('class="chap"')) texts.set(id, chapter(id, html));
}
for (const id of texts.keys()) if (!CH[id]) problems.push(`${id}: in index.html but not in CH (js/dati/capitoli.js)`);
for (const id of Object.keys(CH)) if (!texts.has(id)) problems.push(`${id}: in CH (js/dati/capitoli.js) but without a text in index.html`);
for (const [id, t] of texts) {
  for (const p of new Set(t.places.map(x => x[0]))) if (!PL[p]) problems.push(`${id}: unknown place data-p="${p}" (js/dati/luoghi.js)`);
  for (const n of new Set(t.terms.map(x => x[0]))) if (!NOTE[id]?.[n] && !glossary.has(n)) problems.push(`${id}: missing note data-n="${n}" (js/dati/note.js)`);
}

/* ---------- index of names ---------- */

const escape = t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
// Whole-word search; the plain includes() first makes it about ten times faster than the regex alone.
const word = t => {
  const whole = new RegExp(`(^|[^\\p{L}\\p{N}])${escape(t)}(?![\\p{L}\\p{N}])`, 'u');
  return { test: text => text.includes(t) && whole.test(text) };
};

const nomi = {};
for (const [id, notes] of Object.entries(NOTE)) {
  for (const [key, [name, , hidden]] of Object.entries(notes)) {
    if (hidden === 'x') continue;
    const list = (nomi[name] ??= []);
    if (list.some(e => e[0] === id)) continue; // the same person can have two notes in one chapter
    list.push([id, texts.get(id)?.terms.find(t => t[0] === key)?.[1] ?? 0]);
  }
}
for (const name of NOT_PEOPLE) delete nomi[name];
for (const [from, to] of Object.entries(MERGE)) {
  if (!nomi[from]) continue;
  nomi[to] ??= [];
  for (const entry of nomi[from]) if (!nomi[to].some(x => x[0] === entry[0])) nomi[to].push(entry);
  delete nomi[from];
}
// A single word of a name (a surname, say) counts only if no other person has it.
const clean = t => t.replace(/[«»(),.:;]/g, '');
const owners = {};
for (const name of Object.keys(nomi)) {
  const words = name.split(/\s+/);
  if (words.some(t => /^[a-zà-ÿ]/.test(t))) continue;
  for (const t of words.map(clean)) if (t.length >= 4 && !COMMON.has(t)) (owners[t] ??= new Set()).add(name);
}
const namePatterns = Object.keys(nomi).filter(n => !AMBIGUOUS.has(n)).map(name => [name,
  [name, ...name.split(/\s+/).map(clean).filter(t => owners[t]?.size === 1), ...(ALIASES[name] ?? [])].map(word)]);

/* ---------- index of places ---------- */

const luoghi = {};
for (const [id, t] of texts) {
  for (const [place, legends] of t.places) {
    const list = (luoghi[place] ??= []);
    const entry = list.find(x => x[0] === id);
    if (!entry) list.push([id, legends]);
    else if (!legends) entry[1] = 0;
  }
}
const placePatterns = Object.keys(luoghi).filter(k => PL[k]?.[0].length >= 4).map(k => [k, word(PL[k][0])]);

// Names and places also count where the text mentions them without a note or a link.
for (const [id, t] of texts) {
  if (!CH[id]) continue;
  for (const [name, patterns] of namePatterns) {
    if (nomi[name].some(e => e[0] === id)) continue;
    if (patterns.some(r => r.test(t.canon))) nomi[name].push([id, 0]);
    else if (patterns.some(r => r.test(t.legends))) nomi[name].push([id, 1]);
  }
  for (const [place, pattern] of placePatterns) {
    const entry = luoghi[place].find(e => e[0] === id);
    if (entry && !entry[1]) continue;
    if (pattern.test(t.canon)) { if (entry) entry[1] = 0; else luoghi[place].push([id, 0]); }
    else if (!entry && pattern.test(t.legends)) luoghi[place].push([id, 1]);
  }
}

/* ---------- search box ---------- */

const PLC = Object.fromEntries(Object.entries(PL).map(([k, v]) => [k, v.slice(0, 3)]));
const NIDX = [];
const seen = new Set();
for (const [id, notes] of Object.entries(NOTE)) {
  for (const [name, description, hidden] of Object.values(notes)) {
    if (hidden || seen.has(name)) continue;
    seen.add(name);
    NIDX.push([name, description, id, texts.get(id)?.title.trim() ?? '']);
  }
}

/* ---------- writing ---------- */

// One entry per line, so that git shows what changed.
const object = o => '{\n' + Object.entries(o).map(([k, v]) => `${JSON.stringify(k)}:${JSON.stringify(v)}`).join(',\n') + '\n}';
const array = a => '[\n' + a.map(v => JSON.stringify(v)).join(',\n') + '\n]';
const HEADER = '/* Generated by scripts/aggiorna_cronache.mjs: do not edit by hand. */\n';
const output = {
  'js/dati/indici.js': `${HEADER}const nomi=${object(nomi)};\nconst luoghi=${object(luoghi)};\n`,
  'js/dati/ricerca.js': `${HEADER}const PLC=${object(PLC)};\nconst NIDX=${array(NIDX)};\n`,
};
output['index.html'] = page.replace(/((?:href|src)=")((?:css|js|tema)\/[^"?]+)(?:\?v=\w+)?(")/g, (all, before, name, after) =>
  `${before}${name}?v=${createHash('sha256').update(output[name] ?? read(name)).digest('hex').slice(0, 8)}${after}`);

const current = name => { try { return read(name); } catch { return ''; } };
const stale = Object.keys(output).filter(name => output[name] !== current(name));

for (const p of problems) console.error('PROBLEM ' + p);
if (CHECK_ONLY) {
  if (stale.length) console.error('OUT OF DATE ' + stale.join(', ') + ': run node scripts/aggiorna_cronache.mjs');
} else {
  for (const name of stale) writeFileSync(join(DIR, name), output[name]);
  console.log(stale.length ? 'updated: ' + stale.join(', ') : 'already up to date');
}
console.log(`${texts.size} chapters, ${Object.keys(nomi).length} names, ${Object.keys(luoghi).length} places, ${problems.length} problems`);
process.exitCode = problems.length || (CHECK_ONLY && stale.length) ? 1 : 0;
