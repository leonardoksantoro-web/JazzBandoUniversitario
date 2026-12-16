"""Dottorati Unict: https://www.unict.it/bandi/post-laurea/dottorati-di-ricerca — tabella A.A. | Data | Scadenza | Bando | Esito, dal più recente.
L'albo Unict (unict.py) non legge questa categoria. Se la scadenza è stata posticipata la cella ha due date: vale l'ultima."""
import re
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unict-dottorato'
ENTE = 'Università di Catania'
BASE = 'https://www.unict.it'
PAGINA = BASE + '/bandi/post-laurea/dottorati-di-ricerca'
DATA = r'\d{1,2}/\d{1,2}/20\d\d'


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=30).html_content
    righe = re.findall(r'<tr>(<td class="views-field views-field-field-anno-accademico">.*?)</tr>', h, re.S)
    if not righe:
        raise RuntimeError('Dottorati Unict: nessuna riga nella tabella, struttura cambiata?')
    out = []
    for r in righe:
        td = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        a = re.search(r'<a href="([^"]+)">(.*?)</a>', td[3] if len(td) > 3 else '', re.S)
        date = re.findall(DATA, td[2]) if len(td) > 2 else []
        if not a or not date:
            continue
        scadenza, titolo = data(date[-1]), testo(a[2])
        if not scadenza or scadenza < oggi or SCARTA.search(titolo):
            continue
        out.append({
            'id': f'albo-{SLUG}-' + re.sub(r'[^a-z0-9-]', '', a[1].rstrip('/').rsplit('/', 1)[1].lower())[:120], 'fonte': 'Dottorati Unict', 'ente': ENTE,
            'titolo': titolo[:300], 'scadenza': scadenza, 'url': BASE + a[1] if a[1].startswith('/') else a[1], 'urlFonte': PAGINA,
            'pubblicato': data(td[1]) or '', 'extra': f'Dottorato di ricerca, A.A. {testo(td[0])}', 'tipoCerto': 'Dottorato',
        })
    return out
