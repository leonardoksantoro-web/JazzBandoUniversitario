"""Albo Foro Italico: uniroma4.it, tipo di post WordPress 'concorsi-e-bandi' (REST senza testo); la scadenza ("Scade il 4 Gennaio, 2027") sta nella pagina del bando."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'uniroma4'
ENTE = 'Università di Roma Foro Italico'
API = 'https://www.uniroma4.it/index.php/wp-json/wp/v2/'
FONTE = 'https://www.uniroma4.it/index.php/informazioni-e-trasparenza/concorsi-e-selezioni/'


def raccogli(oggi):
    dopo = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=60)).isoformat()
    cat = {c['id']: c['name'] for c in Fetcher.get(API + 'categoria-bandi?per_page=100', impersonate='chrome', timeout=30).json()}
    post = Fetcher.get(f'{API}concorsi-e-bandi?per_page=40&after={dopo}T00:00:00&_fields=id,date,link,title,categoria-bandi', impersonate='chrome', timeout=30).json()
    if not isinstance(post, list):
        raise RuntimeError('Albo Foro Italico: risposta REST inattesa')
    out = []
    for x in post[:40]:
        titolo = testo(x['title']['rendered'])
        if SCARTA.search(titolo):
            continue
        time.sleep(0.4)
        p = Fetcher.get(x['link'], impersonate='chrome', timeout=30)
        m = re.search(r'Scade il\s*([^<]{6,30}?\d{4})', p.html_content)
        scadenza = data(m[1].replace(',', '')) if m else None
        if not scadenza or scadenza < oggi:
            continue
        out.append({
            'id': f'albo-{SLUG}-{x["id"]}', 'fonte': 'Albo Foro Italico', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
            'pubblicato': x['date'][:10], 'url': x['link'], 'urlFonte': FONTE,
            'extra': ', '.join(cat.get(c, '') for c in x.get('categoria-bandi', [])),
        })
    return out
