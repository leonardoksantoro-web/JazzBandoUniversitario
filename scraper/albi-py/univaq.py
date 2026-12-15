"""Albo L'Aquila: protocollo.univaq.it/albo/ (albo Titulus di Cineca, ma a 6 colonne: senza la tipologia, quindi titulus() di unife.py
non lo legge). `titulus6()` serve anche agli altri albi Titulus a 6 colonne (unite.py, unitus.py lo importano da qui).
Stesse regole di titulus(): scadenza nell'oggetto, altrimenti fine pubblicazione se l'affissione dura al massimo 45 giorni."""
import re, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from unife import SCAD, DOPO, BANDO

SLUG = 'univaq'
ENTE = "Università dell'Aquila"
# atti che seguono il bando scritti in coda all'oggetto ("... - 2°Verbale - valutazione titoli", "- APPROVAZIONE ATTI"), o riservati agli interni
CODA = re.compile(r'errata corrige|^decreto (di )?(regolarit|utilizz|nomin|ammission)|decreto (di )?ammission|verbale|approvazione atti|ammission[ei] (candidati|colloquio)|ammessi|avviso interno|interpello|valutazione (dei )?titoli|(data|avviso|ammissione( al)?) colloquio|regolarit. (formale )?(degli )?atti|rinnovo incarico|avviso (della |di )?prova|consultazione pubblica|semestre filtro|apertura urne|d\.?r\.?_? ?affidamento|^d\.?r\.? .{0,40}(integrazione|utilizzo)', re.I)


def titulus6(url, slug, ente, fonte, oggi, richiedente=''):
    """Bandi aperti da un albo Titulus a 6 colonne (numero, data, richiedente, oggetto, inizio, fine). `richiedente`: prefisso da togliere."""
    p = Fetcher.get(url, impersonate='chrome', timeout=90)
    if p.status != 200:
        raise RuntimeError(f'{fonte}: HTTP {p.status}')
    righe = [r for r in p.css('tr') if len(r.css('td')) == 6]
    if len(righe) < 2:
        raise RuntimeError(f"{fonte}: tabella dell'albo vuota, struttura cambiata?")
    out, visti = [], set()
    for r in righe:
        td = r.css('td')
        a = td[3].css('a')
        if not a:
            continue
        titolo = testo(a[0].get_all_text())
        if SCARTA.search(titolo) or DOPO.search(titolo[:120]) or CODA.search(titolo) or not BANDO.search(titolo):
            continue
        inizio, fine = data(testo(td[4].get_all_text())), data(testo(td[5].get_all_text()))
        m = SCAD.search(titolo)
        scadenza = data(m[1]) if m else None
        if not scadenza and inizio and fine and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days <= 45:
            scadenza = fine
        if not scadenza or scadenza < oggi:
            continue
        href = a[0].attrib['href']
        file = re.search(r'files%2F(\d+)', href)
        idd = f'albo-{slug}-' + (file[1] if file else testo(td[0].get_all_text()) + '-' + (inizio or ''))
        if idd in visti:
            continue
        visti.add(idd)
        strutt = testo(td[2].get_all_text()).replace(richiedente, '').strip(' -')
        out.append({
            'id': idd, 'fonte': fonte, 'ente': ente, 'titolo': titolo[:400], 'scadenza': scadenza,
            'url': href if href.startswith('http') else url + href, 'pubblicato': inizio, 'urlFonte': url,
            'extra': strutt,
        })
    return out


def raccogli(oggi):
    return titulus6('https://protocollo.univaq.it/albo/', SLUG, ENTE, "Albo L'Aquila", oggi, "Università degli Studi - L'Aquila - ")
