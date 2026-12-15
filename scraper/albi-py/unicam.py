"""Albo Unicam: www.unicam.it/ateneo/bandi, scheda "Bandi aperti" (tabella Drupal con tipologia e scadenza, 10 per pagina)."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicam'
ENTE = 'Università di Camerino'
URL = 'https://www.unicam.it/ateneo/bandi'
# tipologie dell'albo che non sono bandi per persone
FUORI = re.compile(r'servizi e forniture|gare di appalto|cessione quote|scatti stipendiali|esami di stato', re.I)


def raccogli(oggi):
    out, totale = [], 0
    for pagina in range(15):
        if pagina:
            time.sleep(0.7)  # cortesia verso il server
        p = Fetcher.get(f'{URL}?page=%2C{pagina}', impersonate='chrome', timeout=40)
        if p.status != 200:
            raise RuntimeError(f'Unicam: HTTP {p.status}')
        righe = p.css('#tab1 table tbody tr')
        for r in righe:
            td = r.css('td')
            a = r.css('a[href*="/bandi/"]')
            if len(td) < 2 or not a:
                continue
            totale += 1
            nome = testo(td[0].css('strong')[0].get_all_text()) if td[0].css('strong') else ''
            cat = testo(td[0].css('em')[0].get_all_text()) if td[0].css('em') else ''
            desc = testo(td[0].css('p')[0].get_all_text()) if td[0].css('p') else ''
            scadenza = data(td[1].get_all_text())
            # "Bando 95525 del 27/11/2026" non dice niente: il titolo vero è la descrizione
            titolo = desc[:250] if desc and re.match(r'^(bando|avviso)\b[\s\w.°/-]{0,30}\d', nome, re.I) and len(nome) < 45 else nome
            if not titolo or not scadenza or scadenza < oggi or FUORI.search(cat) or SCARTA.search(titolo):
                continue
            href = a[0].attrib['href']
            out.append({
                'id': 'albo-unicam-' + re.sub(r'[^a-z0-9/-]', '', href.split('/bandi/')[-1].lower())[:150], 'fonte': 'Albo Unicam', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scadenza, 'url': href, 'urlFonte': URL,
                'extra': ' · '.join(x for x in [cat, desc[:250]] if x),
            })
        if not righe or not p.css(f'a[href="?page=%2C{pagina + 1}"]'):
            break
    if not totale:
        raise RuntimeError('Unicam: nessun bando letto, struttura cambiata?')
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
