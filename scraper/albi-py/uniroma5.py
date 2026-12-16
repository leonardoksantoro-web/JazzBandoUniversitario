"""Albo Università Telematica San Raffaele Roma: uniroma5.it/bandi-e-concorsi?y=<anno> elenca i bandi dell'anno, ciascuno con la data di
pubblicazione (span), il titolo (h4) e la lista dei documenti (PDF su assets.ctfassets.net, il primo è "Bando" o "Avviso").
La scadenza è solo nel PDF: si legge per i bandi pubblicati negli ultimi 60 giorni e ancora senza nomina della commissione (tetto 30 PDF).
I bandi con termine dalla Gazzetta Ufficiale non hanno una data nel PDF e restano fuori."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import scadenza_pdf

SLUG = 'uniroma5'
ENTE = 'Università Telematica San Raffaele Roma'
PAGINA = 'https://www.uniroma5.it/bandi-e-concorsi?y='
VOCE = re.compile(r'<span class="text-uppercase small text-muted">\s*([^<]+?)\s*</span>\s*<h4>(.*?)</h4>\s*<ul class="list-group[^"]*">(.*?)</ul>', re.S)


def raccogli(oggi):
    g = datetime.date.fromisoformat(oggi)
    soglia = (g - datetime.timedelta(days=60)).isoformat()
    out, voci, pdf = [], 0, 0
    for anno in sorted({g.year, (g - datetime.timedelta(days=60)).year}, reverse=True):
        time.sleep(0.5)
        h = Fetcher.get(PAGINA + str(anno), impersonate='chrome', timeout=30).html_content
        for pub, titolo, docs in VOCE.findall(h):
            voci += 1
            pubblicato, titolo = data(pub), testo(titolo)
            link = [(u, testo(t)) for u, t in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', docs, re.S)]
            if not pubblicato or pubblicato < soglia or not link or SCARTA.search(titolo):
                continue
            if any(re.search(r'nomina|vincitor|graduatori|regolarit', t, re.I) for _, t in link) or pdf >= 30:
                continue
            url = 'https:' + link[0][0] if link[0][0].startswith('//') else link[0][0]
            pdf += 1
            time.sleep(0.5)
            scadenza = scadenza_pdf(url)
            if not scadenza or scadenza < oggi:
                continue
            out.append({
                'id': f'albo-{SLUG}-{url.split("/")[4] if "ctfassets" in url else url.rsplit("/", 1)[-1][:60]}', 'fonte': 'Albo San Raffaele Roma',
                'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza, 'pubblicato': pubblicato, 'url': url, 'urlFonte': PAGINA + str(anno),
            })
    if not voci:
        raise RuntimeError('Albo San Raffaele Roma: nessun bando nella pagina dell\'anno, struttura cambiata?')
    return out
