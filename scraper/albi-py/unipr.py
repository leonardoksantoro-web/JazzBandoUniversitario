"""Albo Unipr: www.unipr.it/node/100011 (archivio completo dei bandi d'ateneo, Drupal, ordinato per ultimo aggiornamento) — scadenza in ogni scheda."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unipr'
ENTE = 'Università di Parma'
BASE = 'https://www.unipr.it'
URL = BASE + '/node/100011'


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=60)).isoformat()
    out, totale = [], 0
    for pagina in range(25):
        if pagina:
            time.sleep(0.7)  # cortesia verso il server
        p = Fetcher.get(f'{URL}?page={pagina}', impersonate='chrome', timeout=40)
        if p.status != 200:
            raise RuntimeError(f'Unipr: HTTP {p.status}')
        schede = [s for s in p.css('div.mb-5') if s.css('a[href^="/bandi/"]')]
        agg = ''
        for s in schede:
            totale += 1
            a = s.css('a[href^="/bandi/"]')[0]
            titolo = testo(a.get_all_text())
            d = s.css('div.neutral-2-color-a6:not(.card-metadata):not(.card-type)')
            desc = testo(d[0].get_all_text()) if d else ''
            agg = (s.css('.card-type time::attr(datetime)').get() or '')[:10]
            scadenza = None
            for m in s.css('.card-metadata > div'):
                t = testo(m.get_all_text())
                if t.lower().startswith('scadenza'):
                    scadenza = data(t.replace(',', ''))  # "Lunedì, 4 Gennaio, 2027 - 13:00", ora di Roma
            if not scadenza or scadenza < oggi or SCARTA.search(titolo):
                continue
            # "Avviso di selezione Dipartimento di X - Scadenza ..." non dice cosa si cerca: lo dice la descrizione
            if re.match(r'^avviso di selezione\b', titolo, re.I) and desc:
                titolo = re.sub(r'\s*-\s*scadenza.*$', '', titolo, flags=re.I) + ': ' + desc[:200]
            href = a.attrib['href']
            out.append({
                'id': 'albo-unipr-' + href.split('/bandi/')[-1][:150], 'fonte': 'Albo Unipr', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scadenza, 'url': BASE + href, 'urlFonte': URL, 'extra': desc[:300],
            })
        if not schede or (agg and agg < soglia):
            break
    if not totale:
        raise RuntimeError('Unipr: nessun bando letto, struttura cambiata?')
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
