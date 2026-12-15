"""Albo Link Campus: unilink.it/ateneo/bandi-e-concorsi (TYPO3), un riquadro per procedura: titolo h4, "SCADENZA PRESENTAZIONE DOMANDE: 9 DICEMBRE 2026", PDF del bando."""
import re
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unilink'
ENTE = 'Link Campus University'
FONTE = 'https://www.unilink.it/ateneo/bandi-e-concorsi'


def raccogli(oggi):
    p = Fetcher.get(FONTE, impersonate='chrome', timeout=30)
    if p.status != 200:
        raise RuntimeError(f'Albo Link Campus: HTTP {p.status}')
    out, letti = [], 0
    for fr in re.split(r'<div id="c(?=\d+" class="frame)', p.html_content)[1:]:
        t = re.search(r'<h4[^>]*>(.*?)</h4>', fr, re.S)
        sc = re.search(r'SCADENZA PRESENTAZIONE DOMANDE:\s*([^<]+)', fr, re.I)
        if not t or not sc:
            continue
        letti += 1
        titolo, scadenza = testo(t[1]), data(sc[1])
        # le procedure interne (valutazione art. 24 c. 5) sono per chi è già in servizio
        if not scadenza or scadenza < oggi or SCARTA.search(titolo) or re.search(r'procedura interna', titolo, re.I):
            continue
        pdf = re.search(r'href="([^"]+\.pdf)"[^>]*>\s*Bando', fr, re.I) or re.search(r'href="([^"]+\.pdf)"', fr)
        pub = re.search(r'DATA DI PUBBLICAZIONE[^:]*:\s*([^<]+)', fr, re.I)
        corpo = testo(fr.split('</h4>', 1)[1].split('DATA DI PUBBLICAZIONE')[0])
        out.append({
            'id': f'albo-{SLUG}-c{fr.split(chr(34), 1)[0]}', 'fonte': 'Albo Link Campus', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
            'pubblicato': data(pub[1]) if pub else None,
            'url': ('https://www.unilink.it' + pdf[1] if pdf[1].startswith('/') else pdf[1]) if pdf else FONTE, 'urlFonte': FONTE,
            'extra': corpo[:300],
        })
    if not letti:
        raise RuntimeError('Albo Link Campus: nessuna procedura letta, struttura cambiata?')
    return out
