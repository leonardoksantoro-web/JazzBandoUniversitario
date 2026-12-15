"""Albo UniTN: lavoraconnoi.unitn.it (Drupal), sezioni collaborazioni, ricerca, docenti, PTA filtrate su "Nuovi" (procedure aperte) con scadenza."""
import re, time, datetime
from urllib.parse import urljoin
from scrapling.fetchers import Fetcher
from _comune import testo, SCARTA

SLUG = 'unitn'
ENTE = 'Università di Trento'
SEZIONI = {'collaborazioni': 'Collaborazioni', 'contratti-ricerca': 'Contratti di ricerca', 'assegni-ricerca': 'Assegni di ricerca', 'incarichi-ricerca': 'Incarichi di ricerca', 'incarichi-post-doc': 'Incarichi post-doc', 'valutazioni-comparative-gsd': 'Docenti e ricercatori', 'pta-concorsi': 'Personale tecnico-amministrativo', 'pta-mobilita': 'Personale tecnico-amministrativo, mobilità'}


def raccogli(oggi):
    out, visti, letti = [], set(), 0
    for sez, nome in SEZIONI.items():
        for pagina in range(10):
            if letti or pagina:
                time.sleep(0.7)  # cortesia verso il server
            url = f'https://lavoraconnoi.unitn.it/{sez}?field_stato_value=1' + (f'&page={pagina}' if pagina else '')
            p = Fetcher.get(url, impersonate='chrome', timeout=60)
            if p.status != 200:
                raise RuntimeError(f'Albo UniTN: HTTP {p.status} su {url}')
            righe = p.css('div.view-content div.views-row')
            letti += 1
            for r in righe:
                a = r.css('.views-field-title a')
                quando = r.css('time::attr(datetime)').get()
                if not a or not quando:
                    continue
                titolo = testo(' '.join(a[0].css('::text').getall()))
                # shortcut: datetime in UTC, +1h = ora di Roma d'inverno; d'estate una scadenza alle 23:00-24:00 slitterebbe di un giorno (rarissimo)
                d = datetime.datetime.fromisoformat(quando.replace('Z', '+00:00')) + datetime.timedelta(hours=1)
                scadenza = d.date().isoformat()
                if not titolo or SCARTA.search(titolo) or scadenza < oggi:
                    continue
                href = urljoin('https://lavoraconnoi.unitn.it/', a[0].attrib.get('href', ''))
                if href in visti:
                    continue
                visti.add(href)
                dip = re.match(r'^[A-Z0-9]{2,10}\s*-\s*((Dipartimento|Centro|Facolt\w+|Scuola)[^-_]+?)\s*[-_]', titolo)
                out.append({
                    'id': 'albo-unitn-' + href.split('unitn.it/')[-1].strip('/').replace('/', '-')[:180], 'fonte': 'Albo UniTN', 'ente': ENTE,
                    'titolo': titolo[:400], 'scadenza': scadenza, 'url': href, 'urlFonte': f'https://lavoraconnoi.unitn.it/{sez}',
                    'dipartimento': dip[1].strip() if dip else None,
                    'extra': nome + ' · ' + href.split('/')[-2].replace('-', ' '),
                })
            if not righe or 'page=' + str(pagina + 1) not in p.html_content:
                break
    return out
