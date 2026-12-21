#!/usr/bin/env python3
"""Porta nel sito la versione finita delle Cronache della Galassia (repo Pietro0222/cronache, file index.html).
Scrive cronache/index.html con: font del sito al posto di Google Fonts (/fonts/fonts.css, nessuna richiesta esterna),
titolo, descrizione, anteprima per le condivisioni e dati strutturati per Google.
Uso: python3 scripts/copia_cronache.py <percorso di cronache/index.html del repo cronache>"""
import html, json, os, re, sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 'https://cambusadelfalcon.it/cronache/'
T = 'Cronache della Galassia · la storia di Star Wars, era per era'
D = ("La storia della galassia di Star Wars raccontata come un libro di storia: otto volumi, dalle origini della "
     "Vecchia Repubblica al Nuovo Ordine Jedi, con le carte di ogni capitolo, i collegamenti a HOLOMAP e alla timeline. Canon, con Legends attivabile.")

AVV = ('<div class="avv"><p>Cambusa del Falcon è un progetto amatoriale e senza scopo di lucro, non affiliato né approvato da Lucasfilm Ltd. '
       'o The Walt Disney Company. Star Wars e i relativi personaggi, luoghi, marchi e immagini ufficiali appartengono ai rispettivi titolari dei diritti.</p>'
       '<p>I testi sono scritti con l&#39;aiuto dell&#39;intelligenza artificiale a partire da <a href="https://starwars.fandom.com/" target="_blank" rel="noopener">Wookieepedia</a> '
       'e sono rilasciati, come gli originali, con licenza '
       '<a href="https://creativecommons.org/licenses/by-sa/3.0/deed.it" target="_blank" rel="noopener">CC BY-SA 3.0</a>; le fonti sono indicate in fondo a ogni capitolo. '
       'Le carte sono ricostruzioni amatoriali.</p>'
       '<p>Segnalazioni o rimozioni: <a href="mailto:starwarsita.redazione@gmail.com">starwarsita.redazione@gmail.com</a></p>'
       '<p><a class="avv-pr" href="/privacy/">Informativa privacy</a></p></div>')
CSS_AVV = ('.avv{margin-top:22px;padding:16px 8px 0;border-top:1px solid var(--line);font-size:11px;line-height:1.55;color:var(--ink-dim)}'
           '.avv p{margin:0 0 10px}.avv a{font:inherit;color:var(--ink);text-decoration:none}.avv a:hover{color:var(--holo)}'
           '.avv .avv-pr{letter-spacing:.08em;text-transform:uppercase;font-size:10.5px}\n')

def main():
    s = open(sys.argv[1], encoding='utf-8').read()
    # font: via i collegamenti a Google Fonts, al loro posto il foglio del sito
    s, n = re.subn(r'<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\s*', '', s)
    s, m = re.subn(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="/fonts/fonts.css">', s)
    if m != 1: sys.exit('collegamento a Google Fonts non trovato: controllare la testata')
    assert 'fonts.googleapis' not in s and 'fonts.gstatic' not in s, 'restano richieste a Google Fonts'
    # testata per Google
    e = html.escape
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": T, "url": U, "inLanguage": "it", "description": D,
                     "image": U + "anteprima.jpg", "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": "https://cambusadelfalcon.it/"}},
                    ensure_ascii=False).replace('</', '<\\/')
    testa = (f'<title>{e(T)}</title>\n<meta name="description" content="{e(D)}">\n<link rel="canonical" href="{U}">\n'
             '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Cambusa del Falcon">\n<meta property="og:locale" content="it_IT">\n'
             f'<meta property="og:title" content="{e(T)}">\n<meta property="og:description" content="{e(D)}">\n<meta property="og:url" content="{U}">\n'
             f'<meta property="og:image" content="{U}anteprima.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
             '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">\n'
             f'<script type="application/ld+json">{ld}</script>\n')
    s, k = re.subn(r'<title>[^<]*</title>\n', lambda _: testa, s, count=1)
    if k != 1: sys.exit('titolo della pagina non trovato')
    # Pietro (21/12/2026): avvertenze (22/12/2026: testi scritti con l'IA, licenza CC BY-SA anche per i testi adattati) e informativa privacy in fondo al menu laterale (sommario)
    fine_toc = '<a href="#luoghi">Indice dei luoghi</a></div>\''
    if s.count(fine_toc) != 1: sys.exit('fine del sommario non trovata: controllare il menu laterale')
    s = s.replace(fine_toc, fine_toc[:-1] + AVV.replace("'", '&#39;') + "'")
    s, k = re.subn(r'</style>', lambda _: CSS_AVV + '</style>', s, count=1)
    if k != 1: sys.exit('stile della pagina non trovato')
    os.makedirs(os.path.join(RADICE, 'cronache'), exist_ok=True)
    open(os.path.join(RADICE, 'cronache', 'index.html'), 'w', encoding='utf-8').write(s)
    print('cronache/index.html scritto,', len(s.encode()) // 1024, 'KB')

if __name__ == '__main__':
    main()
