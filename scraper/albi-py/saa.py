"""Albo SAA School of Management (Torino): il blog Wix saamanagement.com/blog/categories/bandi incorpora nella pagina il JSON degli ultimi
20 articoli (titolo, estratto, firstPublishedDate, url). Ogni articolo "Bando n. ..." scrive nel testo "Data di scadenza : 16 dicembre 2026".
Si aprono solo gli articoli pubblicati negli ultimi 90 giorni e non di esiti; robots.txt consente tutto tranne ?lightbox=."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'saa'
ENTE = 'SAA School of Management'
PAGINA = 'https://www.saamanagement.com/blog/categories/bandi'
# articoli nel JSON della pagina, escapato dentro uno script: tolto un livello di escape diventa JSON normale
POST = re.compile(r'\{"id":"([0-9a-f-]{36})","title":"(.*?)","excerpt":"(.*?)","firstPublishedDate":"(20\d\d-\d\d-\d\d)[^"]*".*?"slug":"([^"]+)"', re.S)


def raccogli(oggi):
    h = bytes(Fetcher.get(PAGINA, impersonate='chrome', timeout=30).body).decode('utf-8', 'replace')
    post = POST.findall(h.replace('\\"', '"').replace('\\/', '/'))
    if not post:
        raise RuntimeError('Albo SAA: nessun articolo nel JSON del blog, struttura Wix cambiata?')
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).isoformat()
    out, visti = [], set()
    for pid, titolo, estratto, pubblicato, slug in post:
        titolo, estratto = (testo(re.sub(r'\\+n', ' ', x)) for x in (titolo, estratto))  # newline escapati nel JSON
        if pid in visti or pubblicato < soglia or SCARTA.search(titolo) or re.search(r'esit[oi]', titolo, re.I):
            continue
        visti.add(pid)
        url = 'https://www.saamanagement.com/post/' + slug
        time.sleep(1)
        p = bytes(Fetcher.get(url, impersonate='chrome', timeout=30).body).decode('utf-8', 'replace')
        corpo = testo(p[p.find('<article'):p.find('</article>')])
        m = re.search(r'Data di scadenza\s*:?\s*(\d{1,2}\s+\w+\s+20\d\d|\d{1,2}/\d{1,2}/20\d\d)', corpo, re.I)
        scadenza = data(m[1]) if m else None
        if not scadenza or scadenza < oggi:
            continue
        out.append({
            'id': f'albo-{SLUG}-{slug[:80]}', 'fonte': 'Albo SAA', 'ente': ENTE,
            'titolo': f'{titolo}: {estratto}'[:400], 'scadenza': scadenza, 'pubblicato': pubblicato, 'url': url, 'urlFonte': PAGINA,
            'extra': corpo[corpo.find('Descrizione'):][:300],
        })
    return out
