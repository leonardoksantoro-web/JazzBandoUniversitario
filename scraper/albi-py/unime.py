"""Albo Unime: https://www.unime.it/bandi-e-concorsi/tutti-i-bandi (filtro "Selezioni aperte") — professori, ricercatori, PTA, studenti, post-laurea di tutto l'ateneo."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unime'
ENTE = 'Università di Messina'
BASE = 'https://www.unime.it'
LISTA = BASE + '/bandi-e-concorsi/tutti-i-bandi?field_categoria_bando_target_id_1=All&title=&field_struttura_target_id=All&stato_bando=aperto'


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for pagina in range(30):
        if pagina:
            time.sleep(0.7)  # cortesia verso il server
        p = Fetcher.get(LISTA + (f'&page={pagina}' if pagina else ''), impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Unime: HTTP {p.status}')
        righe = p.css('.bandi-elenco__row')
        for r in righe:
            a = r.css('.bandi-elenco__title a')
            if not a:
                continue
            totale += 1
            href = a[0].attrib.get('href', '')
            titolo = testo(' '.join(a[0].css('::text').getall()))
            # la seconda data della colonna è la scadenza ("Data di scadenza: 30/12/2026 12:00")
            date = [testo(x) for x in r.css('.col-lg-4 div::text').getall() if data(x)]
            scadenza = data(date[-1]) if date else None
            if not href or not scadenza or scadenza < oggi or SCARTA.search(titolo) or href in visti:
                continue
            visti.add(href)
            pub = data(r.css('time::text').get())
            dip = re.search(r"(Dipartimento (?:di |dell'|della |del )[^,–(]+?)(?=\s*[,–(]|\s+-|\s+S\.S\.D|\s+G\.S\.D|$)", titolo)
            b = {
                'id': 'albo-unime-' + href.rstrip('/').split('/')[-1][:150],
                'fonte': 'Albo Unime', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                'url': BASE + href if href.startswith('/') else href, 'urlFonte': BASE + '/bandi-e-concorsi/tutti-i-bandi',
                'extra': 'Selezioni aperte',
            }
            ora = re.search(r'\b(\d{1,2}):(\d{2})\b', date[-1])
            if ora and ora[0] != '00:00':
                b['ora'] = f'{int(ora[1]):02d}:{ora[2]}'
            if pub and pub <= oggi:
                b['pubblicato'] = pub
            if dip:
                b['dipartimento'] = dip[1].strip()
            out.append(b)
        if not righe or 'page=' + str(pagina + 1) not in p.body.decode('utf-8', 'replace'):
            break
    if not totale:
        raise RuntimeError('Unime: nessun bando letto, struttura cambiata?')
    return out
