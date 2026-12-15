"""Albo Unimore: www.unimore.it/it/ateneo/bandi (elenco Drupal, 10 per pagina, dal più recente) — incarichi, borse, collaborazioni, docenze di tutto l'ateneo.
La scadenza sta nella descrizione ("Scadenza presentazione domande: ... 21/12/2026"); i bandi senza scadenza nel testo (solo nel PDF su Titulus) si saltano."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unimore'
ENTE = 'Università di Modena e Reggio Emilia'
BASE = 'https://www.unimore.it'
SCAD = re.compile(r'scadenz\w*.{0,80}?(\d{1,2}[/.-]\d{1,2}[/.-]20\d{2}|\d{1,2}\s+[a-z]+\s+20\d{2})', re.I | re.S)


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).isoformat()
    out, totale = [], 0
    for pagina in range(25):
        if pagina:
            time.sleep(0.7)  # cortesia verso il server
        p = Fetcher.get(f'{BASE}/it/ateneo/bandi?page={pagina}', impersonate='chrome', timeout=40)
        if p.status != 200:
            raise RuntimeError(f'Unimore: HTTP {p.status}')
        righe = p.css('.bandi-elenco__row')
        pub = ''
        for r in righe:
            a = r.css('.bandi-elenco__title a')
            if not a:
                continue
            totale += 1
            a = a[0]
            titolo = testo(a.get_all_text())
            d = r.css('.descrizione')
            desc = testo(d[0].get_all_text()) if d else ''
            pub = (r.css('time::attr(datetime)').get() or '')[:10]
            m = SCAD.search(desc) or SCAD.search(titolo)
            scadenza = data(m[1]) if m else None
            if not scadenza or scadenza < oggi or SCARTA.search(titolo):
                continue
            href = a.attrib['href']
            out.append({
                'id': 'albo-unimore-' + href.rstrip('/').split('/')[-1][:150], 'fonte': 'Albo Unimore', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scadenza, 'url': BASE + href if href.startswith('/') else href,
                'pubblicato': pub or None, 'urlFonte': BASE + '/it/ateneo/bandi', 'extra': desc[:300],
            })
        if not righe or (pub and pub < soglia):
            break
    if not totale:
        raise RuntimeError('Unimore: nessun bando letto, struttura cambiata?')
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
