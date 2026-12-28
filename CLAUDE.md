# cambusadelfalcon.it

Sito statico pubblicato con GitHub Pages dal branch `main`: ogni push su `main` va online. Nessun passaggio di build su GitHub.

## Regole generali

- Lavora su un branch e apri una pull request. Niente commit diretti su `main`, tranne quelli automatici delle notizie.
- Codice e commenti in inglese; testi del sito in italiano.
- Nessuna richiesta a servizi esterni dalle pagine: font, immagini e script sono serviti dal sito.
- Se una pagina salva qualcosa di nuovo nel browser (localStorage), aggiorna `privacy/index.html` e `en/privacy/index.html`.

## Cosa si modifica a mano e cosa no

| Cartella | Come si modifica |
|---|---|
| `cronache/` | A mano, file per file: vedi sotto |
| `timeline/` | Dati in `timeline/dati/`, modello in `timeline/sorgente/`, poi `python3 scripts/genera_timeline.py` |
| `archivio/` | Mai a mano: è la build Astro copiata da `scripts/copia_archivio.py` |
| `notizie/` | Mai a mano: la aggiorna ogni 10 minuti `.github/workflows/notizie.yml` |
| `holomap/`, `en/holomap/` | Leggi prima la descrizione in testa agli script `scripts/*holomap*.py`, `scripts/porte_sistemi.py` e `scripts/i18n/` |

## Cronache della Galassia

**L'originale è la cartella `cronache/` di questo repo.** Il file unico `index.html` del repo `Pietro0222/cronache` e la sua catena di ricostruzione (`ricostruisci_tutto.sh`, `build_unita.py`, `*_post.py`) non si usano più.

Non fare mai queste cose:
- riunire la pagina in un file solo, o copiarci sopra una pagina generata altrove;
- creare script che correggono la pagina con cerca e sostituisci: si modifica direttamente il file giusto.

### Dove sta cosa

| File | Contenuto |
|---|---|
| `index.html` | Testata e testi: una `<section class="view" id="v-…">` per capitolo |
| `css/01…11` | Stili. Il numero è l'ordine di caricamento: a parità di peso vince l'ultimo |
| `tema/tema.css`, `tema/tema.js` | Tema chiaro e pulsante del tema |
| `js/dati/capitoli.js` | Volumi e parti (`VOLS`), introduzioni (`INTRO`), capitoli (`CH`) |
| `js/dati/luoghi.js` | Luoghi e coordinate (`PL`) |
| `js/dati/note.js` | Note sui nomi, per capitolo (`NOTE`) |
| `js/dati/opere.js` | «Dove vederlo o leggerlo» (`WATCH`); lo legge anche `genera_timeline.py` |
| `js/dati/glossario.js` | Termini spiegati in tutti i capitoli (`GLOSS`) |
| `js/dati/dossier.js` | Presentazione di ogni parte dei volumi, nello stesso ordine di `VOLS` (`DOSS`) |
| `js/dati/carte.js`, `aree.js`, `rotte.js`, `regioni.js` | Carte dei capitoli, territori, rotte, regioni della galassia (`REG`). `aree.js` pesa 5 MB: cercaci dentro, non leggerlo intero |
| `js/dati/indici.js`, `ricerca.js` | **Generati**, non modificarli |
| `js/01…11` | Logica della pagina, nell'ordine di caricamento |

### Dopo ogni modifica

```
node scripts/aggiorna_cronache.mjs
```

Controlla i capitoli, ricalcola gli indici e la ricerca, aggiorna le versioni `?v=` dei file. Deve finire con `0 problems`. Con `--controlla` verifica soltanto, senza scrivere.

Le eccezioni dell'indice dei nomi (voci che non sono persone, nomi da unire, soprannomi) sono in testa a quello script.

Se hai cambiato `WATCH` o il titolo di un capitolo, lancia anche `python3 scripts/genera_timeline.py`.

### Aggiungere un capitolo

1. `js/dati/capitoli.js`: la voce in `VOLS` (nella sua parte) e in `CH`.
2. `index.html`: la sezione, copiando la struttura di un capitolo vicino.
3. `js/dati/carte.js`, `note.js`, `opere.js`: carta, note e opere, con lo stesso identificativo.
4. Il comando qui sopra, poi una prova nel browser.

### Aspetto

- Ogni modifica va provata con tema scuro e chiaro, Legends acceso e spento, su computer e su telefono (verticale).
- Per i colori usa le variabili di `css/01-base.css` (`--ink`, `--void`, `--holo`, `--line`…): il tema chiaro le ridefinisce. Un colore scritto a mano nei CSS richiede anche la sua versione in `tema/tema.css`.
- Il colore dell'era è `--era`, quello del volume `--c`: nel tema chiaro vengono scuriti da soli.

### Testi

Voce, contenuti e termini seguono `docs/regole-di-scrittura.md` e `GLOSSARY.md` del repo `Pietro0222/cronache`. La fonte Wookieepedia va sempre indicata in fondo al capitolo.

## Provare il sito

```
python3 -m http.server 8000
```

Poi apri http://localhost:8000/cronache/. Aprire il file direttamente non basta: i percorsi dei font partono dalla radice del sito.
