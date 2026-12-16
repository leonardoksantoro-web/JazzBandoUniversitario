"""Albo Università Telematica Leonardo da Vinci (UniDav): unidav.it/index.php/lavora-con-noi è una sola pagina di avvisi separati da righe
di trattini bassi. Ogni avviso ha il link al PDF col titolo, poi "APERTURA ISCRIZIONI ..." e "CHIUSURA ISCRIZIONI 30 Novembre 2026" (la scadenza),
infine nomine, verbali e graduatorie. Le date sono spezzate da <span>: i tag si tolgono senza aggiungere spazi. Niente robots.txt (404)."""
import re, html
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unidav'
ENTE = 'Università Telematica Leonardo da Vinci'
PAGINA = 'https://www.unidav.it/index.php/lavora-con-noi'


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=30).html_content
    if '>AVVISI</h1>' not in h:
        raise RuntimeError('Albo UniDav: titolo "AVVISI" sparito da Lavora con noi, struttura cambiata?')
    h = h[h.find('>AVVISI</h1>') + 12:h.find('<footer')]
    blocchi = re.split(r'_{20,}', h)
    out, chiusure = [], 0
    for b in blocchi:
        piatto = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', b)))
        m = re.search(r'CHIUSURA ISCRIZIONI\s*(\d{1,2}\s*\w+\s*20\d\s?\d)', piatto, re.I)
        if not m:
            continue
        chiusure += 1
        scadenza = data(re.sub(r'(20\d)\s(\d)', r'\1\2', m[1]))
        pdf = re.search(r'href="(https?://www\.unidav\.it/[^"]+\.pdf)"', b)
        titolo = testo(piatto.split('APERTURA ISCRIZIONI')[0].split('Allegato')[0])
        if not scadenza or scadenza < oggi or not pdf or SCARTA.search(titolo):
            continue
        out.append({
            'id': f'albo-{SLUG}-{pdf[1].rsplit("/", 1)[-1][:-4][:80]}', 'fonte': 'Albo UniDav', 'ente': ENTE,
            'titolo': titolo[:400], 'scadenza': scadenza, 'url': pdf[1], 'urlFonte': PAGINA,
        })
    if not chiusure:
        raise RuntimeError('Albo UniDav: nessuna "CHIUSURA ISCRIZIONI" in Lavora con noi, struttura cambiata?')
    return out
