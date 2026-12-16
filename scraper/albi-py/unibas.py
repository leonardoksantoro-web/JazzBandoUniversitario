"""Albo Unibas: titulus-unibas.cineca.it/albo/ (Titulus di Cineca, ma con 6 colonne: manca "Tipologia / Ambito",
quindi titulus() di _titulus7.py non lo legge). Stesse regole: scadenza nell'oggetto, altrimenti fine pubblicazione se l'affissione dura <= 45 giorni.
La trasparenza (unibas.patisweb.it) ha un controllo anti-bot: non si usa."""
import re, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _titulus7 import SCAD, DOPO, BANDO

SLUG = 'unibas'
ENTE = 'Università della Basilicata'
URL = 'https://titulus-unibas.cineca.it/albo/'
# decreti che non aprono una selezione
ALTRO = re.compile(r'proroga termine di conclusione|regolamento|approvazione', re.I)


def raccogli(oggi):
    p = Fetcher.get(URL, impersonate='chrome', timeout=90)
    if p.status != 200:
        raise RuntimeError(f'Albo Unibas: HTTP {p.status}')
    righe = [r for r in p.css('tr') if len(r.css('td')) == 6 and r.css('td a')]
    if not righe:
        raise RuntimeError('Albo Unibas: tabella dell\'albo vuota, struttura cambiata?')
    out, visti = [], set()
    for r in righe:
        td = r.css('td')
        a = td[3].css('a')
        if not a:
            continue
        titolo = testo(a[0].get_all_text())
        if SCARTA.search(titolo) or DOPO.search(titolo[:120]) or ALTRO.search(titolo) or not BANDO.search(titolo):
            continue
        inizio, fine = data(testo(td[4].get_all_text())), data(testo(td[5].get_all_text()))
        m = SCAD.search(titolo)
        scadenza = data(m[1]) if m else None
        if not scadenza and inizio and fine and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days <= 45:
            scadenza = fine
        href = a[0].attrib['href']
        file = re.search(r'files%2F(\d+)', href)
        id_ = 'albo-unibas-' + (file[1] if file else testo(td[0].get_all_text()) + '-' + (inizio or ''))
        if not scadenza or scadenza < oggi or id_ in visti:
            continue
        visti.add(id_)
        strutt = testo(td[2].get_all_text())
        out.append({
            'id': id_, 'fonte': 'Albo Unibas', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
            'url': URL + href if not href.startswith('http') else href, 'pubblicato': inizio, 'urlFonte': URL,
            'dipartimento': re.sub(r'\s+-\s+[A-Z]+$', '', strutt) if strutt.lower().startswith('dipartimento') else None,
            'extra': strutt,
        })
    return out
