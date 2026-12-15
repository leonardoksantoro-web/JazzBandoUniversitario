"""Albo IULM: www.iulm.it/it/iulm/reclutamento/<tipo> — pagine con un blocco "lista-avviso-singolo" per bando,
date nel testo ("Pubblicato il 26 novembre 2026 - Scadenza il 28 dicembre 2026 ore 16.30")."""
import re, time
from urllib.parse import urljoin
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'iulm'
ENTE = 'Università IULM'
PAGINE = {
    '/it/iulm/reclutamento/reclutamento-docenti': 'Reclutamento docenti',
    '/it/iulm/reclutamento/assegni-ricerca': 'Assegni di ricerca',
    '/it/iulm/reclutamento/cobtratti-ricerca': 'Contratti di ricerca',
    '/it/iulm/reclutamento/incarichi-post-doc': 'Incarichi post-doc',
    '/it/iulm/reclutamento/progetto-pnrr': 'Progetti PNRR',
    '/it/vivere-in-iulm/attivita-curriculari-e-extracurriculari/lavorare-in-universita/collaborazione-studenti-servizi-universita': 'Collaborazione studenti',
}


def raccogli(oggi):
    out, visti, blocchi = [], set(), 0
    for path, nome in PAGINE.items():
        url = 'https://www.iulm.it' + path
        time.sleep(0.5)  # cortesia verso il server
        p = Fetcher.get(url, impersonate='chrome', timeout=60)
        if p.status != 200:
            raise RuntimeError(f'Albo IULM: HTTP {p.status} su {url}')
        for b in p.css('div.lista-avviso-singolo'):
            blocchi += 1
            titolo = testo(' '.join(b.css('h3 ::text').getall()))
            corpo = testo(' '.join(b.css('::text').getall()))
            m = re.search(r'scadenz\w*(?: il| ore [\d.:]+ del)?\s*(.{0,25})', corpo, re.I)
            scadenza = data(m[1]) if m else None
            if not titolo or not scadenza or scadenza < oggi or SCARTA.search(titolo):
                continue
            pdf = next((h for h in b.css('a::attr(href)').getall() if re.search(r'bando', h, re.I)), None) or b.css('a::attr(href)').get()
            chiave = re.sub(r'\W+', '-', f'{nome}-{titolo}'.lower())[:150]
            if chiave in visti:
                continue
            visti.add(chiave)
            pub = re.search(r'pubblicat\w* il\s*(.{0,25})', corpo, re.I)
            out.append({
                'id': f'albo-iulm-{chiave}', 'fonte': 'Albo IULM', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
                'pubblicato': data(pub[1]) if pub else None, 'url': urljoin(url, pdf) if pdf else url, 'urlFonte': url,
                'extra': f'{nome} · {corpo[:300]}',
            })
    if not blocchi:
        raise RuntimeError('Albo IULM: nessun avviso letto, struttura cambiata?')
    return out
