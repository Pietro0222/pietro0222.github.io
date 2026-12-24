"""Porta nel sito l'Archivio già costruito (progetto Astro nella cartella ARCHIVIO di Pietro).
Uso: npx astro build nel progetto, poi  python3 scripts/copia_archivio.py <progetto>/dist
Sostituisce per intero la cartella archivio/ e il blocco dell'Archivio nella sitemap. Non modificare archivio/ a mano."""
import datetime, os, re, shutil, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); dist = sys.argv[1]; qui = os.path.join(RADICE, 'archivio')
assert os.path.exists(os.path.join(dist, 'codex', 'index.html')), 'dist non sembra l\'Archivio'
shutil.rmtree(qui, ignore_errors=True); shutil.copytree(dist, qui, ignore=shutil.ignore_patterns('.DS_Store'))
pagine = sorted(os.path.relpath(d, qui).replace(os.sep, '/').replace('.', '', 1) if d == qui else os.path.relpath(d, qui).replace(os.sep, '/') + '/' for d, _, f in os.walk(qui) if 'index.html' in f)
oggi = datetime.date.today().isoformat(); INIZIO, FINE = '  <!-- Archivio: inizio (scripts/copia_archivio.py) -->\n', '  <!-- Archivio: fine -->\n'
blocco = INIZIO + ''.join(f'  <url><loc>https://cambusadelfalcon.it/archivio/{p}</loc><lastmod>{oggi}</lastmod></url>\n' for p in pagine) + FINE
p = os.path.join(RADICE, 'sitemap.xml'); x = open(p, encoding='utf-8').read(); x = re.sub(re.escape(INIZIO) + '.*?' + re.escape(FINE), '', x, flags=re.S)
open(p, 'w', encoding='utf-8').write(x.replace('</urlset>', blocco + '</urlset>')); print(len(pagine), 'pagine')
