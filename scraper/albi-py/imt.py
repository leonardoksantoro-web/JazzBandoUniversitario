"""Albo IMT Lucca: www.imtlucca.it/opportunita-di-lavoro (posizioni aperte: post-doc, borse, assegni, PTA) + gli annunci in homepage.
La scadenza ("Application deadline", es. "29 ott 2026 13:00") sta solo nella scheda di ogni posizione: si apre ognuna."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import testo, SCARTA

SLUG = 'imt'
ENTE = 'Scuola IMT Alti Studi Lucca'
BASE = 'https://www.imtlucca.it'
URL = BASE + '/opportunita-di-lavoro'
MESI = {m: i for i, m in enumerate(['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'], 1)}


def scadenza(p):
    for h in p.css('h3'):
        if 'deadline' in h.get_all_text().lower() or 'scadenza' in h.get_all_text().lower():
            m = re.search(r'(\d{1,2})\s+([a-z]{3})[a-z]*\.?\s+(20\d{2})', testo(h.parent.get_all_text()).lower())
            if m and m[2] in MESI:
                return f'{m[3]}-{MESI[m[2]]:02d}-{int(m[1]):02d}'
    return None


def raccogli(oggi, url=URL):
    lista = Fetcher.get(url, impersonate='chrome', timeout=40)
    if lista.status != 200:
        raise RuntimeError(f'IMT: HTTP {lista.status}')
    link = lista.css('a[href^="/jobopportunity/"]::attr(href)').getall()
    if not link and 'Nessun risultato' not in lista.html_content:
        raise RuntimeError('IMT: elenco posizioni senza annunci né "Nessun risultato", struttura cambiata?')
    # la homepage annuncia anche posizioni che l'elenco a volte non mostra ancora
    link += Fetcher.get(BASE + '/homepage', impersonate='chrome', timeout=40).css('a[href^="/jobopportunity/"]::attr(href)').getall()
    out = []
    for href in list(dict.fromkeys(link))[:40]:
        time.sleep(0.5)  # cortesia verso il server
        p = Fetcher.get(BASE + href, impersonate='chrome', timeout=40)
        if p.status != 200:
            continue
        titolo = testo(p.css('h1')[0].get_all_text()) if p.css('h1') else ''
        sc = scadenza(p)
        if not titolo or not sc or sc < oggi or SCARTA.search(titolo):
            continue
        out.append({
            'id': 'albo-imt-' + href.rstrip('/').split('/')[-1][:150], 'fonte': 'Albo IMT', 'ente': ENTE,
            'titolo': titolo, 'scadenza': sc, 'url': BASE + href, 'urlFonte': URL,
            'extra': testo(' '.join(p.css('main p::text').getall()))[:300],
        })
    return out
