"""Albo Cassino: unicas.it/ateneo/bandi-di-concorso/ ha i concorsi aperti in un array JS (originalConcorsi):
[titolo, struttura, destinatari, scadenza gg/mm/aaaa, url relativo]."""
import re, json
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicas'
ENTE = 'Università di Cassino e del Lazio Meridionale'
FONTE = 'https://www.unicas.it/ateneo/bandi-di-concorso/'


def raccogli(oggi):
    h = Fetcher.get(FONTE, impersonate='chrome', timeout=30).html_content
    m = re.search(r'originalConcorsi\s*=\s*(\[.*?\])\s*;?\s*(?:let|var|const|function)\s', h, re.S)
    if not m:
        raise RuntimeError('Albo Cassino: array originalConcorsi non trovato, struttura cambiata?')
    out = []
    for titolo, struttura, destinatari, sc, url in json.loads(re.sub(r',\s*\]$', ']', m[1])):  # l'array JS ha la virgola finale
        titolo, scadenza = testo(titolo), data(sc)
        if not scadenza or scadenza < oggi or SCARTA.search(titolo):
            continue
        slug = url.strip('/').rsplit('/', 1)[-1]
        out.append({
            'id': f'albo-{SLUG}-{slug[:80]}', 'fonte': 'Albo Cassino', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
            'url': 'https://www.unicas.it' + url if url.startswith('/') else url, 'urlFonte': FONTE,
            'dipartimento': (('Dipartimento di ' + testo(struttura)) if struttura and struttura != 'Ateneo' else None),
            'extra': f'destinatari: {testo(destinatari)}',
        })
    return out
