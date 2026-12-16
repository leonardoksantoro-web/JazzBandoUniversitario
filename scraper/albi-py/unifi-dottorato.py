"""Dottorati Unifi: la pagina "Dottorati di ricerca" ha un riquadro a fisarmonica per bando ("Bando Pegaso 2026 - scadenza 6 agosto 2026"),
(o un paragrafo aperto) con il testo, il link alla domanda online e il PDF del decreto. La scadenza si legge dal testo ("Scadenza ... 19 ottobre 2026"), o dal titolo.
robots.txt chiede Crawl-delay 5: qui si scarica una pagina sola."""
import re
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unifi-dottorato'
ENTE = 'Università di Firenze'
BASE = 'https://www.unifi.it'
PAGINA = BASE + '/it/studia-con-noi/cosa-studiare/dottorati-master-e-scuole-di-specializzazione/dottorati-di-ricerca-0'
DATA = r'(\d{1,2}/\d{1,2}/20\d\d|\d{1,2}\s+\w+\s+20\d\d)'


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=30).html_content
    # un blocco per titolo di paragrafo: quasi tutti a fisarmonica, qualcuno aperto
    voci = h.split('field--name-field-titolo-paragrafo">')[1:]
    if not voci:
        raise RuntimeError('Dottorati Unifi: nessun riquadro di bando, struttura cambiata?')
    out = []
    for v in voci:
        titolo = testo(v[:v.find('</h2>')])
        corpo = testo((re.search(r'field--name-field-testo-paragrafo[^>]*>(.*?)</div>', v, re.S) or ['', ''])[1])
        # "Riapertura termini ... 17 giugno, ore 12" non ha l'anno: vale la prima data piena dopo "Scadenza"
        m = re.search(r'scadenza[^0-9]{0,60}?' + DATA, corpo, re.I) or re.search(r'scadenza\s+' + DATA, titolo, re.I)
        scadenza = data(m[1]) if m else None
        if not titolo or not scadenza or scadenza < oggi or SCARTA.search(titolo):
            continue
        pdf = re.search(r'href="([^"]+\.pdf)"', v)
        url = (BASE + pdf[1] if pdf[1].startswith('/') else pdf[1]) if pdf else PAGINA
        nome = re.sub(r'\s*-\s*scadenza.*$', '', titolo, flags=re.I)
        out.append({
            'id': f'albo-{SLUG}-' + re.sub(r'[^a-z0-9]+', '-', (pdf[1].rsplit('/', 1)[1][:-4] if pdf else nome).lower()).strip('-')[:100],
            'fonte': 'Dottorati Unifi', 'ente': ENTE, 'titolo': f'Dottorato di ricerca, {nome}: {corpo}'[:300] if corpo else nome,
            'scadenza': scadenza, 'url': url, 'urlFonte': PAGINA, 'extra': corpo[:300], 'tipoCerto': 'Dottorato',
        })
    return out
