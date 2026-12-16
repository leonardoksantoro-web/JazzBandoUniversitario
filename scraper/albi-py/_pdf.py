"""Scadenza letta dal PDF del bando, per gli atenei che la scrivono solo lì.
Il PDF si legge in memoria (pymupdf), senza salvarlo. Solo PDF con testo: le scansioni si saltano (l'OCR è troppo lento per un albo)."""
import re
import pymupdf
from scrapling.fetchers import Fetcher
from _comune import data

DATA = r'(\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*20\d{2}|\d{1,2}\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+20\d{2})'
# la data che segue una di queste frasi è la scadenza delle domande
CHIAVE = re.compile(r'(scadenz\w*|entro e non oltre|entro il|entro le ore[^.]{0,30}?del|termine (?:perentorio )?(?:per la presentazione|di presentazione|ultimo)|deadline|no later than|by)[^.]{0,120}?' + DATA, re.I | re.S)


def testo_pdf(url, pagine=4, **kw):
    """Testo delle prime pagine del PDF ('' se non è un PDF o non ha testo)."""
    r = Fetcher.get(url, impersonate='chrome', timeout=40, **kw)
    if r.status != 200 or not bytes(r.body[:5]) == b'%PDF-':
        return ''
    doc = pymupdf.open(stream=bytes(r.body), filetype='pdf')
    return '\n'.join(p.get_text() for p in doc.pages(0, min(pagine, doc.page_count)))


def scadenza_pdf(url, **kw):
    """Scadenza delle domande scritta nel PDF ('YYYY-MM-DD'), o None. Prende la data più lontana tra quelle vicine a una frase di scadenza."""
    t = re.sub(r'[ \t]+', ' ', testo_pdf(url, **kw))
    date = [data(m.group(2).replace(' ', '')) if '/' in m.group(2) or '-' in m.group(2) or '.' in m.group(2) else data(m.group(2)) for m in CHIAVE.finditer(t)]
    date = [d for d in date if d]
    return max(date) if date else None
