"""Albo Uniurb: www.uniurb.it/ateneo/utilita/albo-ufficiale-di-ateneo (copia dell'albo Titulus in una tabella #pubblicazioni, senza tipologia).
Stesse regole dell'albo Titulus (_titulus7.py): scadenza nell'oggetto, altrimenti fine pubblicazione se l'affissione dura al massimo 45 giorni.
I concorsi per docenti e PTA passano da PICA Cineca, già coperto altrove."""
import re, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _titulus7 import SCAD, DOPO, BANDO

SLUG = 'uniurb'
ENTE = 'Università di Urbino Carlo Bo'
URL = 'https://www.uniurb.it/ateneo/utilita/albo-ufficiale-di-ateneo'


def raccogli(oggi):
    p = Fetcher.get(URL, impersonate='chrome', timeout=60)
    if p.status != 200:
        raise RuntimeError(f'Uniurb: HTTP {p.status}')
    righe = [r for r in p.css('#pubblicazioni tbody tr') if len(r.css('td')) == 6]
    if not righe:
        raise RuntimeError('Uniurb: tabella dell\'albo vuota, struttura cambiata?')
    out = []
    for r in righe:
        td = r.css('td')
        titolo = testo(re.split(r'<hr', td[3].html_content)[0])
        a = td[3].css('a[href*="titulus"]')
        if not a or SCARTA.search(titolo) or DOPO.search(titolo[:160]) or not BANDO.search(titolo):
            continue
        inizio, fine = data(testo(td[4].get_all_text())), data(testo(td[5].get_all_text()))
        m = SCAD.search(titolo)
        scadenza = data(m[1]) if m else None
        if not scadenza and inizio and fine and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days <= 45:
            scadenza = fine
        if not scadenza or scadenza < oggi:
            continue
        href = a[0].attrib['href']
        file = re.search(r'files/(\d+)', href)
        strutt = testo(td[2].get_all_text())
        out.append({
            'id': 'albo-uniurb-' + (file[1] if file else testo(td[0].get_all_text()) + '-' + (inizio or '')),
            'fonte': 'Albo Uniurb', 'ente': ENTE, 'titolo': titolo[:400].capitalize() if titolo.isupper() else titolo[:400],
            'scadenza': scadenza, 'url': href, 'pubblicato': inizio, 'urlFonte': URL,
            'dipartimento': re.sub(r'^.*? - ', '', strutt) if re.search(r'dipartiment', strutt, re.I) else None,
        })
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
