"""Albo IUL: www.iuline.it/concorsi/ (WordPress, ogni bando con Scadenza e Pubblicato nella lista, ordinata per pubblicazione).
Il server non manda il certificato intermedio (GlobalSign GCC R46 AlphaSSL CA 2025): la verifica TLS resta attiva
con un bundle certifi + quell'intermedio (certs/globalsign-gcc-r46-alphassl-ca-2025.pem, preso dall'AIA del certificato)."""
import re, time, pathlib, tempfile, certifi
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'iul'
ENTE = 'IUL Università Telematica'
LISTA = 'https://www.iuline.it/concorsi/'
INTERMEDIO = pathlib.Path(__file__).parent / 'certs' / 'globalsign-gcc-r46-alphassl-ca-2025.pem'


def bundle():
    b = pathlib.Path(tempfile.gettempdir()) / 'jazzbando-ca-iul.pem'
    b.write_text(certifi.contents() + '\n' + INTERMEDIO.read_text())
    return str(b)


def raccogli(oggi):
    ca, out = bundle(), []
    for pagina in range(1, 6):
        time.sleep(0.5)  # cortesia verso il server
        url = LISTA + (f'page/{pagina}/' if pagina > 1 else '')
        p = Fetcher.get(url, impersonate='chrome', timeout=60, verify=ca)
        if p.status != 200:
            raise RuntimeError(f'Albo IUL: HTTP {p.status} su {url}')
        art = p.css('article.type-concorsi')
        if not art and pagina == 1:
            raise RuntimeError('Albo IUL: nessun concorso nella lista, struttura cambiata?')
        aperti = 0
        for a in art:
            info = {testo(' '.join(d.css('strong::text').getall())).rstrip(': ').lower(): data(testo(' '.join(d.css('::text').getall())))
                    for d in a.css('.bottom__info')}
            scad, link = info.get('scadenza'), a.css('a[href*="/concorsi/"]')
            titolo = testo(' '.join(a.css('h2 ::text').getall()))[:400]
            if not scad or scad < oggi or not link or SCARTA.search(titolo):
                continue
            aperti += 1
            num = re.search(r'post-(\d+)', a.attrib.get('class', ''))
            href = link[0].attrib['href']
            out.append({
                'id': f'albo-iul-{num[1] if num else href.rstrip("/").rsplit("/", 1)[-1][:120]}', 'fonte': 'Albo IUL', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scad, 'url': href, 'urlFonte': LISTA,
                **({'pubblicato': info['pubblicato']} if info.get('pubblicato') else {}),
                'extra': testo(' '.join(a.css('.iscrizioni::text').getall())),
            })
        # lista per pubblicazione: una pagina intera senza bandi aperti = fine
        if not aperti or f'page/{pagina + 1}/' not in p.html_content:
            break
    return out
