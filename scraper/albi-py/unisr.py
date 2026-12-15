"""Albo UniSR: www.unisr.it/reclutamento-docenti/<tipo>[/<facoltà>] — pagine a fisarmonica, una voce per bando con "scadenza ...: <data>" nel testo.
Le domande per post-doc, RTT e professori passano da PICA; collaborazioni su progetti di ricerca e contratti/incarichi stanno solo qui."""
import re, time
from urllib.parse import urljoin
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unisr'
ENTE = 'Università Vita-Salute San Raffaele'
BASE = 'https://www.unisr.it/reclutamento-docenti/'
TIPI = {'progetti-ricerca': 'Collaborazioni su progetti di ricerca', 'contratti-ricerca': 'Contratti di ricerca', 'incarichi-post-doc': 'Incarichi post-doc',
        'incarichi-ricerca': 'Incarichi di ricerca', 'assegni-ricerca': 'Assegni di ricerca', 'procedure-selezione': 'Ricercatori a tempo determinato',
        'procedure-I-II-fascia': 'Professori di prima e seconda fascia'}
FACOLTA = {'': 'Facoltà di Medicina e Chirurgia', '/filosofia': 'Facoltà di Filosofia', '/psicologia': 'Facoltà di Psicologia'}


def raccogli(oggi):
    out, visti, voci = [], set(), 0
    for tipo, nome in TIPI.items():
        for suf, fac in FACOLTA.items():
            if tipo == 'progetti-ricerca' and suf:
                continue  # pagina unica
            url = BASE + tipo + suf
            time.sleep(0.5)  # cortesia verso il server
            p = Fetcher.get(url, impersonate='chrome', timeout=60)
            if p.status == 404:
                continue
            if p.status != 200:
                raise RuntimeError(f'Albo UniSR: HTTP {p.status} su {url}')
            for w in p.css('div.wrapper-component'):
                titolo = testo(' '.join(w.css('div.handler-accordion ::text').getall()))
                corpo = testo(' '.join(w.css('div.target-accordion ::text').getall()))
                if not titolo or not corpo:
                    continue
                voci += 1
                m = re.search(r'scadenza[^:]{0,40}:\s*(.{0,25})', corpo, re.I)
                scadenza = data(m[1]) if m else None
                if not scadenza or scadenza < oggi or SCARTA.search(titolo):
                    continue
                chiave = w.css('div.handler-accordion::attr(data-collapse-name)').get() or re.sub(r'\W', '', titolo)[:60]
                if chiave in visti:
                    continue
                visti.add(chiave)
                pdf = next((h for h in w.css('div.target-accordion a::attr(href)').getall() if '.pdf' in h.lower() and re.search(r'bando', h, re.I)), None)
                pubbl = re.search(r'pubblicazione[^:]{0,40}:\s*(.{0,25})', corpo, re.I)
                out.append({
                    'id': f'albo-unisr-{chiave}', 'fonte': 'Albo UniSR', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
                    'pubblicato': data(pubbl[1]) if pubbl else None,
                    'url': urljoin(url, pdf) if pdf else url, 'urlFonte': url, 'dipartimento': fac,
                    'extra': f'{nome} · {corpo[:300]}',
                })
    if not voci:
        raise RuntimeError('Albo UniSR: nessuna voce letta, struttura cambiata?')
    return out
