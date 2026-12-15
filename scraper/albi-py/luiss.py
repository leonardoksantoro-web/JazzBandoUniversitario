"""Albo LUISS: pagine "Bandi di selezione" della ricerca competitiva e applicata (luiss.it/it/ricerca/...): un titolo h3/h4 per bando,
poi "Data di pubblicazione" e "Scadenza per la presentazione..." in chiaro, poi il link al bando."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'luiss'
ENTE = 'LUISS Guido Carli'
PAGINE = {
    'https://www.luiss.it/it/ricerca/ricerca-competitiva/bandi-di-selezione-ricerca-competitiva': 'ricerca competitiva: contratti di collaborazione e borse di ricerca su progetti finanziati',
    'https://www.luiss.it/it/ricerca/ricerca-applicata/bandi-di-selezione-ricerca-applicata': 'ricerca applicata: borse di ricerca nei centri Luiss',
}


def raccogli(oggi):
    out, letti = [], 0
    for fonte, cat in PAGINE.items():
        p = Fetcher.get(fonte, impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Albo LUISS: HTTP {p.status} su {fonte}')
        for blocco in re.split(r'(?=<h[34][ >])', p.html_content)[1:]:
            t = re.match(r'<h[34][^>]*>(.*?)</h[34]>', blocco, re.S)
            corpo = testo(blocco)
            sc = re.search(r'scadenza[^:]*:(.{0,80})', corpo, re.I)
            if not t or not sc:
                continue
            letti += 1
            titolo = testo(t[1])
            # "entro il 1° dicembre 2025", "(27.11.2026)": data() vuole il numero attaccato al mese
            scadenza = data(re.sub(r'(\d)°\s*', r'\1 ', sc[1]))
            if not scadenza or scadenza < oggi or SCARTA.search(titolo) or re.match(r'indagine esplorativa', titolo, re.I):
                continue
            a = re.search(r'href="([^"]+)"', blocco)
            url = a[1] if a else fonte
            url = 'https://www.luiss.it' + url if url.startswith('/') else url
            pub = re.search(r'pubblicazione:\s*(.{0,30})', corpo, re.I)
            out.append({
                'id': f'albo-{SLUG}-{url.rstrip("/").rsplit("/", 1)[1][:80] if a else re.sub(r"[^a-z0-9]+", "-", titolo.lower())[:80]}',
                'fonte': 'Albo LUISS', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                'pubblicato': data(pub[1]) if pub else None, 'url': url, 'urlFonte': fonte, 'extra': cat,
            })
        time.sleep(0.4)
    if not letti:
        raise RuntimeError('Albo LUISS: nessun bando letto, struttura cambiata?')
    return out
