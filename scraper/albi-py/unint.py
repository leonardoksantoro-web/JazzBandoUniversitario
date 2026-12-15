"""Albo UNINT: unint.eu/ateneo/concorsi-e-selezioni/ (elenco JetEngine dal più recente): categoria, titolo h4, data di pubblicazione, scadenza;
ogni voce porta alla scheda /concorsi-selezioni/<slug>/."""
import re
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unint'
ENTE = 'UNINT Università degli Studi Internazionali di Roma'
FONTE = 'https://www.unint.eu/ateneo/concorsi-e-selezioni/'


def raccogli(oggi):
    p = Fetcher.get(FONTE, impersonate='chrome', timeout=30)
    if p.status != 200:
        raise RuntimeError(f'Albo UNINT: HTTP {p.status}')
    out, visti = [], set()
    pezzi = re.split(r'href="(https://www\.unint\.eu/concorsi-selezioni/[^"]+)"', p.html_content)
    # il link della scheda chiude la voce: il blocco di una voce è il testo che precede il suo href
    for blocco, url in zip(pezzi[0::2], pezzi[1::2]):
        t = re.search(r'<h4[^>]*>(.*?)</h4>', blocco, re.S)
        sc = re.search(r'scadenza:</strong>\s*([^<]+)', blocco)
        if not t or not sc or url in visti:
            continue
        visti.add(url)
        cat = re.search(r'dynamic-terms__link">([^<]+)', blocco)
        cat = testo(cat[1]) if cat else ''
        titolo, scadenza = testo(t[1]), data(sc[1])
        if not scadenza or scadenza < oggi or SCARTA.search(titolo) or re.search(r'elezion', cat, re.I):
            continue
        pub = re.search(r'pubblicazione:</strong>\s*([^<]+)', blocco)
        out.append({
            'id': f'albo-{SLUG}-{url.rstrip("/").rsplit("/", 1)[1][:80]}', 'fonte': 'Albo UNINT', 'ente': ENTE, 'titolo': titolo,
            'scadenza': scadenza, 'pubblicato': data(pub[1]) if pub else None, 'url': url, 'urlFonte': FONTE, 'extra': cat,
        })
    if not visti:
        raise RuntimeError('Albo UNINT: nessun bando letto, struttura cambiata?')
    return out
