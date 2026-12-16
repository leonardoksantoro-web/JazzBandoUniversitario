"""Scadenza letta dal PDF del bando, per gli atenei che la scrivono solo lì.
Il PDF si legge in memoria (pymupdf), senza salvarlo. Le scansioni si saltano, o con ocr=True passano da RapidOCR locale (lento: il risultato resta in .cache-scadenze.json)."""
import json, os, re
import pymupdf
from scrapling.fetchers import Fetcher
from _comune import data

DATA = r'(\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*20\d{2}|\d{1,2}\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+20\d{2})'
# la data che segue una di queste frasi è la scadenza delle domande
CHIAVE = re.compile(r'(scadenz\w*|entro e non oltre|entro il|entro le ore[^.]{0,30}?del|termine (?:perentorio )?(?:per la presentazione|di presentazione|ultimo)|deadline|no later than|by)[^.]{0,120}?' + DATA, re.I | re.S)


# "scadenza del progetto", "concluse entro il": date di fine attività, non delle domande
FINE = re.compile(r'progett|conclus|durata|termin\w* dell[ae] attivit', re.I)
CACHE = os.path.join(os.path.dirname(__file__), '.cache-scadenze.json')
_ocr = None


def _testo_ocr(doc, pagine):
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    righe = []
    for p in doc.pages(0, min(pagine, doc.page_count)):
        res, _ = _ocr(p.get_pixmap(dpi=150).tobytes('png'))
        righe += [r[1] for r in (res or [])]
    return '\n'.join(righe)


def testo_pdf(url, pagine=8, ocr=False, **kw):
    """Testo delle prime pagine del PDF ('' se non è un PDF o non ha testo e ocr=False)."""
    r = Fetcher.get(url, impersonate='chrome', timeout=40, **kw)
    if r.status != 200 or not bytes(r.body[:5]) == b'%PDF-':
        return ''
    doc = pymupdf.open(stream=bytes(r.body), filetype='pdf')
    t = '\n'.join(p.get_text() for p in doc.pages(0, min(pagine, doc.page_count)))
    return t if t.strip() or not ocr else _testo_ocr(doc, pagine)


def scadenza_pdf(url, ocr=False, **kw):
    """Scadenza delle domande scritta nel PDF ('YYYY-MM-DD'), o None. Prende la data più lontana tra quelle vicine a una frase di scadenza.
    ocr=True: i PDF scansionati passano dall'OCR locale; l'esito (anche None) resta in cache e il PDF non si rilegge."""
    cache = json.load(open(CACHE, encoding='utf8')) if ocr and os.path.exists(CACHE) else {}
    if url in cache:
        return cache[url]
    t = re.sub(r'[ \t]+', ' ', testo_pdf(url, ocr=ocr, **kw))
    date = [data(m.group(2).replace(' ', '')) if '/' in m.group(2) or '-' in m.group(2) or '.' in m.group(2) else data(m.group(2)) for m in CHIAVE.finditer(t) if not FINE.search(m.group(0))]
    date = [d for d in date if d]
    esito = max(date) if date else None
    if ocr:
        cache[url] = esito
        json.dump(cache, open(CACHE, 'w', encoding='utf8'))
    return esito
