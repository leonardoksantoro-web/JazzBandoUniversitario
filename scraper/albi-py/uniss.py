"""Albo Uniss: https://www.uniss.it/it/bandi-di-concorso-e-gare — elenchi "Attivi" per docenti/ricercatori/assegnisti, PTA, studenti e post-lauream, altri bandi."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'uniss'
ENTE = 'Università di Sassari'
BASE = 'https://www.uniss.it'
SEZIONI = {
    'bandi-docenti-attivi': 'Bandi per docenti, ricercatori e assegnisti di ricerca',
    'bandi-pta-attivi': 'Bandi per il personale tecnico amministrativo',
    'bandi-gli-studenti-e-post-lauream-attivi': 'Bandi per gli studenti e post-lauream',
    'altri-bandi-attivi': 'Altri bandi',
}


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for sez, nome in SEZIONI.items():
        url_fonte = f'{BASE}/it/{sez}'
        for pagina in range(20):
            time.sleep(0.7)  # cortesia verso il server
            p = Fetcher.get(url_fonte + (f'?page={pagina}' if pagina else ''), impersonate='chrome', timeout=30)
            if p.status != 200:
                raise RuntimeError(f'Uniss: HTTP {p.status} su {sez}')
            voci = p.css('.bando-elenco')
            for v in voci:
                a = v.css('.bando-elenco__titolo a')
                if not a:
                    continue
                totale += 1
                href = a[0].attrib.get('href', '')
                titolo = testo(' '.join(a[0].css('::text').getall()))
                # <time datetime="2027-06-30T12:00:00Z">Mercoledì, 30 Giugno 2027</time>: il testo è la data locale
                scadenza = data(v.css('.bando-elenco__data time::text').get())
                if not href or not scadenza or scadenza < oggi or SCARTA.search(titolo) or href in visti:
                    continue
                visti.add(href)
                ruolo = testo(' '.join(v.css('.bando-elenco__ruolo::text').getall()))
                ora = re.search(r'(\d{1,2})[:.](\d{2})', ' '.join(v.css('.bando-elenco__orario::text').getall()))
                b = {
                    'id': 'albo-uniss-' + href.rstrip('/').split('/')[-1][:150],
                    'fonte': 'Albo Uniss', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                    'url': BASE + href if href.startswith('/') else href, 'urlFonte': url_fonte,
                    'extra': ' · '.join(x for x in (ruolo, nome) if x),
                }
                if ora:
                    b['ora'] = f'{int(ora[1]):02d}:{ora[2]}'
                out.append(b)
            if not voci or f'page={pagina + 1}' not in p.body.decode('utf-8', 'replace'):
                break
    if not totale:
        raise RuntimeError('Uniss: nessun bando letto, struttura cambiata?')
    return out
