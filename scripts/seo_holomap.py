#!/usr/bin/env python3
"""Testata per i motori di ricerca della pagina italiana di HOLOMAP (holomap/index.html).
Titolo, descrizione, anteprima grande, dati strutturati. Si rilancia dopo ogni aggiornamento della mappa da MAPPA;
la pagina inglese prende i suoi testi da scripts/i18n/genera_en.py (funzione testata)."""
import json, os, re, html as H

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITO = 'https://cambusadelfalcon.it'

TITOLO = 'Mappa interattiva della galassia di Star Wars · HOLOMAP'
DESC = ('Mappa interattiva della galassia di Star Wars in italiano: oltre 6.500 sistemi canon, pianeti e lune, '
        'quadranti, regioni, settori, rotte iperspaziali ed ere della saga.')
ROBOTS = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'


def dati_strutturati(nome, url, lingua, desc, altri_nomi, sito_lingua):
    return [
        {"@context": "https://schema.org", "@type": "WebPage", "name": nome, "alternateName": altri_nomi, "url": url,
         "inLanguage": lingua, "description": desc, "image": f"{SITO}/holomap/anteprima.jpg",
         "isPartOf": {"@type": "WebSite", "name": "Cambusa del Falcon", "url": f"{SITO}/"},
         "about": {"@type": "Thing", "name": "Star Wars", "sameAs": "https://en.wikipedia.org/wiki/Star_Wars"},
         "mainEntity": {"@type": "WebApplication", "name": "HOLOMAP", "url": url, "applicationCategory": "ReferenceApplication",
                        "operatingSystem": "Web browser", "inLanguage": lingua, "isAccessibleForFree": True,
                        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
                        "featureList": sito_lingua}},
    ]


def applica(s, titolo, desc, url, lingua, altri_nomi, funzioni):
    e = lambda t: H.escape(t, quote=True)
    s = re.sub(r'<title>.*?</title>', f'<title>{e(titolo)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(titolo)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
    if '<meta name="robots"' not in s:
        s = s.replace('<link rel="canonical"', ROBOTS + '\n<link rel="canonical"', 1)
    ld = json.dumps(dati_strutturati(titolo, url, lingua, desc, altri_nomi, funzioni), ensure_ascii=False)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + ld + '</script>', s, count=1, flags=re.S)
    return s


FUNZIONI_IT = ['Oltre 6.500 sistemi stellari canon', 'Pianeti, lune e stazioni esplorabili', 'Quadranti della griglia galattica',
               'Regioni e settori', 'Rotte iperspaziali', 'Territori nelle ere della saga', 'Ricerca per nome']
ALTRI_IT = ['Mappa della galassia di Star Wars', 'Mappa galattica di Star Wars', 'Mappa dei pianeti di Star Wars',
            'Atlante olografico della galassia di Star Wars']

FONT_LOCALI = '<link rel="stylesheet" href="/fonts/fonts.css">'
def font_locali(s):
    """Privacy: i font si servono dal sito (/fonts/), niente richieste a Google prima del consenso."""
    s = re.sub(r'<link rel="preconnect" href="https://fonts\.(gstatic|googleapis)\.com"[^>]*>\n?', '', s)
    s = re.sub(r'<link[^>]*href="https://fonts\.googleapis\.com/css2[^"]*"[^>]*>', FONT_LOCALI, s)
    assert 'fonts.googleapis' not in s and 'fonts.gstatic' not in s
    return s

if __name__ == '__main__':
    p = os.path.join(RADICE, 'holomap', 'index.html')
    s = open(p).read()
    n = applica(s, TITOLO, DESC, f'{SITO}/holomap/', 'it', ALTRI_IT, FUNZIONI_IT)
    n = font_locali(n)
    assert n.count('<meta name="robots"') == 1 and TITOLO in n
    open(p, 'w').write(n)
    print('testata italiana aggiornata' if n != s else 'testata italiana già aggiornata')
