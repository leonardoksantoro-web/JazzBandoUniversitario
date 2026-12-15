"""Albo UniBg: protocollo.unibg.it/albo/viewer (Titulus Cineca, una tabella HTML con tutti gli atti in pubblicazione).

Qui vive anche titulus(), usata dagli altri albi Titulus (uniupo, unibs, iuss, uninsubria, sissa, iuav, unive, units, uniud).
"""
import re, datetime
from urllib.parse import urljoin
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unibg'
ENTE = 'Università di Bergamo'

# deve parlare di una selezione...
BANDO = re.compile(r'\b(bando|avviso|selezion|procedura comparativa|valutazione comparativa|conferimento|concorso|indizione|manifestazione di interesse|call)', re.I)
# ...e non essere un atto successivo, una gara o una comunicazione interna (ovunque nel testo: i titoli iniziano con "Decreto n. ... -")
NO = re.compile(r'\b(approvazione (degli |della |delle )?(atti|graduatori|verbal)|nomina|commission|esit[oi] (della|del|delle|dei|negativ|selezion|procedur|valutazion)|^esit|graduatori|ammess|calendario|convocazion|rettific|errata corrige|revoca|annullament|proroga|differimento|verbal|vincitor|elenco|criteri|diario|vigilanza|designazione|elezion|progression|benefici|sussidi|tabella|aggiudic|affidamento diretto|fornitur|acquist|appalt|gara\b|cig\b|contrarre|sorteggio|decadenz|rinuncia|subentr|scorrimento|presa d.atto|pubblicazione (degli )?atti|esercizio della professione|esame di stato|reperimento|telelavoro|bando interno|finanziamento di progetti|assegno di cura|locazion|ricognizione interna|modific)', re.I)
PREFISSO = re.compile(r'^(pubblicazione\s+)?(decret[oi]|determin\w*|d\.\s?r\.|provvediment\w*|disposizion\w*)\b[^–]{0,140}?\s[-–]\s+', re.I)


def titulus(viewer, slug, ente, fonte, oggi, mio=None):
    """Albo Titulus: scadenza = fine pubblicazione (l'albo ritira il bando alla scadenza delle domande).
    mio: regex sul richiedente per scartare gli atti di altri atenei ripubblicati (es. mobilità)."""
    p = Fetcher.get(viewer, impersonate='chrome', timeout=60)
    if p.status != 200:
        raise RuntimeError(f'{fonte}: HTTP {p.status}')
    righe = p.css('table#fbody tr')
    if len(righe) < 3:
        raise RuntimeError(f'{fonte}: tabella vuota, viewer cambiato?')
    out, visti = [], set()
    for r in righe[1:]:
        td = r.css('td')
        if len(td) < 6:
            continue
        a = td[3].css('a')
        if not a:
            continue
        grezzo = testo(' '.join(a[0].css('::text').getall()))
        titolo = PREFISSO.sub('', grezzo).strip(' -–')
        richiedente = testo(' '.join(td[2].css('::text').getall()))
        if not titolo or SCARTA.search(titolo) or NO.search(grezzo) or not BANDO.search(grezzo):
            continue
        if mio and 'universit' in richiedente.lower() and not re.search(mio, richiedente, re.I):
            continue
        inizio, fine = data(' '.join(td[4].css('::text').getall())), data(' '.join(td[5].css('::text').getall()))
        nel = re.search(r'scadenz\w*(.{0,40})', grezzo, re.I)
        if nel and data(nel[1]):
            fine = data(nel[1])  # la scadenza scritta nell'oggetto ("scadenza 14/01/2027", "Scadenza 16 dicembre 2026") vince sulla fine pubblicazione
        elif fine and inizio and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days > 75:
            continue  # shortcut: affissioni oltre 75 giorni sono pubblicità legale, non una scadenza: si saltano (come l'albo Unipi)
        if not fine or fine < oggi:
            continue
        href = a[0].attrib.get('href', '')
        fid = re.search(r'files(?:%2F|/)(\d+)-', href)
        num = testo(' '.join(td[0].css('::text').getall()))
        chiave = fid[1] if fid else f'{inizio}-{num}'
        if chiave in visti:
            continue
        visti.add(chiave)
        dip = re.search(r'(Dipartimento\b[^|]*)$', richiedente)
        out.append({
            'id': f'albo-{slug}-{chiave}', 'fonte': fonte, 'ente': ente, 'titolo': titolo[:400], 'scadenza': fine,
            'pubblicato': inizio, 'url': urljoin(p.url, href), 'urlFonte': viewer,
            'dipartimento': dip[1].strip() if dip else None,
            'extra': testo(' '.join(td[6].css('::text').getall())) if len(td) > 6 else '',  # tipologia (unipv); il richiedente sviava il tipo ("...Docente e Ricercatore")
        })
    return out


def raccogli(oggi):
    return titulus('https://protocollo.unibg.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniBg', oggi, mio=r'bergamo')
