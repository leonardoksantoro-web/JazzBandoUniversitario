"""Albo Suor Orsola Benincasa: unisob.na.it/universita/concorsidocenti/ ha una pagina per tipo di procedura (professori, RTT, contratti di ricerca),
una tabella per concorso (gruppo, SSD, materia, documenti) senza date. La data del bando è nel nome del PDF (..._20261211.pdf), la scadenza solo nel PDF.
Pagine in latin-1; robots.txt chiede Crawl-delay 5. Gli assegni (dopolaurea/assegni/) sono fermi al 2024 e non si leggono."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import testo
from _pdf import scadenza_pdf

SLUG = 'unisob'
ENTE = 'Università Suor Orsola Benincasa'
BASE = 'https://www.unisob.na.it/universita/concorsidocenti/'
PAGINE = ['ord_legge240_art18_c1.htm', 'ord_legge240_art24.htm', 'asso_legge240_art18_c1.htm', 'asso_legge240_art24_c5.htm',
          'asso_legge240_art24.htm', 'contratti_ricerca.htm', 'ricer_td.htm']
PAUSA = 5  # Crawl-delay di robots.txt


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).strftime('%Y%m%d')
    out, tabelle, pdf = [], 0, 0
    for nome in PAGINE:
        time.sleep(PAUSA)
        p = Fetcher.get(BASE + nome + '?vr=1', impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Albo Unisob: HTTP {p.status} su {nome}')
        h = bytes(p.body).decode('latin-1')
        tipo = re.search(r'<p class="tit_5">(.*?)</p>', h, re.S)
        tipo = testo(tipo[1]) if tipo else 'Concorso'
        for t in re.findall(r'<table class="tabgen">(.*?)</table>', h, re.S):
            tabelle += 1
            celle = [testo(c) for c in re.findall(r'<td headers="[^"]*"[^>]*>(.*?)</td>', t, re.S)]
            a = re.search(r'href="([^"]+\.pdf)[^"]*">\s*(?:Bando|Avviso)\s*<', t, re.I)
            d = re.search(r'(20\d{6})[a-z]?\.pdf', a[1]) if a else None
            # i bandi con una commissione già nominata sono chiusi
            if not d or d[1] < soglia or re.search(r'>\s*Commissione', t) or pdf >= 40:
                continue
            url = BASE + a[1]
            pdf += 1
            time.sleep(PAUSA)
            scadenza = scadenza_pdf(url)
            if not scadenza or scadenza < oggi:
                continue
            gsd, ssd, materia = (celle + ['', '', ''])[:3]
            out.append({
                'id': f'albo-{SLUG}-{a[1].rsplit("/", 1)[-1][:-4][:80]}', 'fonte': 'Albo Unisob', 'ente': ENTE,
                'titolo': f'{tipo} - SSD {ssd} {materia}'.strip(), 'scadenza': scadenza, 'url': url, 'urlFonte': BASE + nome,
                'pubblicato': f'{d[1][:4]}-{d[1][4:6]}-{d[1][6:]}', 'extra': f'Gruppo {gsd}, SSD {ssd}, {materia}',
            })
    if not tabelle:
        raise RuntimeError('Albo Unisob: nessuna tabella di concorso letta, struttura cambiata?')
    return out
