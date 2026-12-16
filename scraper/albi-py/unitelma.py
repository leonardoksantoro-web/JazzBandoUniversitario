"""Albo Unitelma Sapienza: la pagina "Selezioni e concorsi" del sito rimanda all'albo online titulus-unitelma.cineca.it (Titulus Cineca, viewer HTML).
Ogni atto resta affisso 90 giorni a prescindere dalla scadenza, quindi la fine pubblicazione non è la scadenza. Si usano i filtri di _titulus_viewer
e la scadenza si legge dal PDF (solo atti affissi negli ultimi 60 giorni): una data scritta, oppure "entro N giorni ... dalla pubblicazione ... sull'albo"
= inizio pubblicazione + N. I PDF sono quasi tutti scansioni con solo la prima pagina in testo: OCR locale, esito in .cache-scadenze.json.
I bandi con termine dalla Gazzetta Ufficiale (RTT) non hanno una data calcolabile dall'albo e restano fuori."""
import re, time, datetime, json, os
import pymupdf
from urllib.parse import urljoin
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import scadenza_pdf, _testo_ocr, CACHE
from _titulus_viewer import BANDO, NO, PREFISSO

SLUG = 'unitelma'
ENTE = 'Unitelma Sapienza'
VIEWER = 'https://titulus-unitelma.cineca.it/albo/viewer?view=html'
# l'OCR toglie gli spazi e a volte salta "entro il termine": "entroiltermineperentoriodi7(sette)giornidecorrentidalgiornosuccessivoallapubblicazionedelpresentebandosull'albo"
RELATIVA = re.compile(r'(?:entro|perentorio)[^.]{0,30}?(\d{1,3})\(?[a-z]*\)?giorni[^.]{0,60}?pubblicazione[^.]{0,40}?(albo|gazzetta)', re.I)


def scadenza(url, inizio):
    s = scadenza_pdf(url)
    if s:
        return s
    cache = json.load(open(CACHE, encoding='utf8')) if os.path.exists(CACHE) else {}
    if url in cache:
        return cache[url]
    r = Fetcher.get(url, impersonate='chrome', timeout=40)
    esito = None
    if r.status == 200 and bytes(r.body[:5]) == b'%PDF-':
        for i in range(min(4, pymupdf.open(stream=bytes(r.body), filetype='pdf').page_count)):
            pagina = pymupdf.open(stream=bytes(r.body), filetype='pdf')
            pagina.select([i])  # una pagina alla volta: l'OCR costa ~20 s a pagina e il termine di solito è a pagina 2
            m = RELATIVA.search(re.sub(r'\s+', '', _testo_ocr(pagina, 1)))
            if m:
                if m[2].lower() == 'albo':
                    esito = (datetime.date.fromisoformat(inizio) + datetime.timedelta(days=int(m[1]))).isoformat()
                break
    cache[url] = esito
    json.dump(cache, open(CACHE, 'w', encoding='utf8'))
    return esito


def raccogli(oggi):
    p = Fetcher.get(VIEWER, impersonate='chrome', timeout=60)
    if p.status != 200:
        raise RuntimeError(f'Albo Unitelma: HTTP {p.status}')
    righe = p.css('table#fbody tr')
    if len(righe) < 3:
        raise RuntimeError('Albo Unitelma: tabella vuota, viewer cambiato?')
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=60)).isoformat()
    out, pdf = [], 0
    for r in righe[1:]:
        td = r.css('td')
        a = td[3].css('a') if len(td) >= 6 else None
        if not a:
            continue
        grezzo = testo(' '.join(a[0].css('::text').getall()))
        titolo = PREFISSO.sub('', grezzo).strip(' -–')
        fine = testo(' '.join(td[5].css('::text').getall()))
        inizio = data(' '.join(td[4].css('::text').getall()))
        if not titolo or SCARTA.search(titolo) or NO.search(grezzo) or not BANDO.search(grezzo) or 'annullat' in fine.lower():
            continue
        if not inizio or inizio < soglia or pdf >= 30:
            continue
        url = urljoin(p.url, a[0].attrib.get('href', ''))
        nel = re.search(r'scad(?:enz\w*|\.)(.{0,40})', grezzo, re.I)  # "scadenza 14/01/2027", "(Scad. 22 dicembre 2026)"
        s = data(nel[1]) if nel else None
        if not s:
            pdf += 1
            time.sleep(0.5)
            s = scadenza(url, inizio)
        if not s or s < oggi:
            continue
        fid = re.search(r'files(?:%2F|/)(\d+)-', url)
        num = testo(' '.join(td[0].css('::text').getall()))
        out.append({
            'id': f'albo-{SLUG}-{fid[1] if fid else inizio + "-" + num}', 'fonte': 'Albo Unitelma', 'ente': ENTE,
            'titolo': titolo[:400], 'scadenza': s, 'pubblicato': inizio, 'url': url, 'urlFonte': VIEWER,
        })
    return out
