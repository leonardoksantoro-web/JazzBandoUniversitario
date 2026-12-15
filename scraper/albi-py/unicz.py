"""Albo UMG: bacheca di web.unicz.it, categorie Bandi e Concorsi (tutorato, assegni, part-time, collaborazioni), Concorsi docenti, Concorsi PTA.
Ogni categoria è una tabella unica (ultimi 5 anni) Pubblicazione | Scadenza | Titolo | Aggiornamento."""
import time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicz'
ENTE = 'Università Magna Græcia di Catanzaro'
BASE = 'https://web.unicz.it'
CATEGORIE = {
    'bandi-ateneo': 'Bandi e Concorsi: tutorato, assegni di ricerca, collaborazioni part-time',
    'concorsi-personale-docente': 'Concorsi Personale Docente',
    'concorsi-personale-tecnico-amministrativo': 'Concorsi Personale Tecnico e Amministrativo',
}


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for cat, nome in CATEGORIE.items():
        if totale:
            time.sleep(0.7)  # cortesia verso il server
        url_fonte = f'{BASE}/it/category/{cat}'
        p = Fetcher.get(url_fonte, impersonate='chrome', timeout=60)
        if p.status != 200:
            raise RuntimeError(f'UMG: HTTP {p.status} su {cat}')
        for r in p.css('table tr'):
            td = r.css('td')
            a = r.css('td a[href*="/it/news/"]')
            if len(td) < 4 or not a:
                continue
            totale += 1
            href = a[0].attrib.get('href', '')
            titolo = testo(' '.join(a[0].css('::text').getall()))
            pub = data(testo(' '.join(td[0].css('::text').getall())))
            scadenza = data(testo(' '.join(td[1].css('::text').getall())))
            if not titolo or not scadenza or scadenza < oggi or SCARTA.search(titolo) or href in visti:
                continue
            visti.add(href)
            b = {
                'id': 'albo-unicz-' + href.split('/it/news/')[1].split('/')[0],
                'fonte': 'Albo UMG', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                'url': BASE + href if href.startswith('/') else href, 'urlFonte': url_fonte, 'extra': nome,
            }
            if pub and pub <= oggi:
                b['pubblicato'] = pub
            out.append(b)
    if not totale:
        raise RuntimeError('UMG: nessun bando letto, struttura cambiata?')
    return out
