"""Albo Unifg: sezioni "Opportunità per la ricerca" e "Bandi per studenti" di www.unifg.it (nodi Drupal con campo "Data di scadenza"),
più l'albo Titulus titulus-unifg.cineca.it (parser in _titulus7.py) per tutto ciò che il sito non elenca."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _titulus7 import titulus

SLUG = 'unifg'
ENTE = 'Università di Foggia'
BASE = 'https://www.unifg.it'
SEZIONI = {
    'it/ricerca/opportunita-la-ricerca/borse-attivita-di-ricerca': 'Borse per attività di ricerca',
    'it/ricerca/opportunita-la-ricerca/assegni-di-ricerca': 'Assegni di ricerca',
    'it/ricerca/opportunita-la-ricerca/incarichi-di-ricerca': 'Incarichi di ricerca',
    'it/ricerca/opportunita-la-ricerca/incarichi-post-doc': 'Incarichi post-doc',
    'it/servizi-e-opportunita/opportunita/bandi-studenti': 'Bandi per studenti',
}


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for sez, nome in SEZIONI.items():
        url_fonte = f'{BASE}/{sez}'
        for pagina in range(10):
            time.sleep(0.7)  # cortesia verso il server
            p = Fetcher.get(url_fonte + (f'?page={pagina}' if pagina else ''), impersonate='chrome', timeout=30)
            if p.status != 200:
                raise RuntimeError(f'Unifg: HTTP {p.status} su {sez}')
            voci = p.css('.views-row article.node')
            for v in voci:
                a = v.css('h2.node__title a')
                if not a:
                    continue
                totale += 1
                href = a[0].attrib.get('href', '')
                titolo = testo(' '.join(a[0].css('::text').getall()))
                # <time datetime="2027-01-11T22:59:59Z">11 Gennaio 2027 - 23:59</time>: il testo è l'ora locale
                sc = testo(v.css('.field--name-field-data-di-scadenza time::text').get())
                scadenza = data(sc)
                if not href or not scadenza or scadenza < oggi or SCARTA.search(titolo) or href in visti:
                    continue
                visti.add(href)
                corpo = testo(' '.join(v.css('.field--name-body ::text').getall()))
                b = {
                    'id': 'albo-unifg-' + href.rstrip('/').split('/')[-1][:150],
                    'fonte': 'Albo Unifg', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                    'url': BASE + href if href.startswith('/') else href, 'urlFonte': url_fonte,
                    'extra': (nome + ' · ' + corpo[:300]).strip(' ·'),
                }
                ora = re.search(r'(\d{1,2}):(\d{2})', sc)
                if ora and ora[0] != '00:00':
                    b['ora'] = f'{int(ora[1]):02d}:{ora[2]}'
                out.append(b)
            if not voci or f'page={pagina + 1}' not in p.body.decode('utf-8', 'replace'):
                break
    if not totale:
        raise RuntimeError('Unifg: nessun bando letto, struttura cambiata?')
    # dall'albo solo le voci che il sito non ha già (l'oggetto dell'albo contiene il titolo della pagina)
    nomi = [b['titolo'].lower() for b in out]
    return out + [b for b in titulus('titulus-unifg.cineca.it', SLUG, ENTE, 'Albo Unifg', oggi) if not any(n in b['titolo'].lower() for n in nomi)]
