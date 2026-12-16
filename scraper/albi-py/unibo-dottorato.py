"""Dottorati Unibo: una pagina per anno accademico (www.unibo.it/.../dottorati/2026-2027) con una scheda per corso:
titolo (h3), "A.A.", area, la riga "expire" ("Bando aperto"/"Bando scaduto") e il link alla pagina del corso.
Solo per i corsi col bando aperto si apre la pagina del corso: ha una riga per tornata ("Scadenza: 08/10/2026 ore 23:59").
Si leggono l'anno accademico in corso e il successivo (pubblicato in primavera; finché non c'è la pagina risponde 404)."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo

SLUG = 'unibo-dottorato'
ENTE = 'Università di Bologna'
BASE = 'https://www.unibo.it/it/studiare/dottorati-master-specializzazioni-e-altra-formazione/dottorati/'


def raccogli(oggi):
    y = datetime.date.fromisoformat(oggi).year
    out, schede = [], 0
    for aa in (f'{y - 1}-{y}', f'{y}-{y + 1}', f'{y + 1}-{y + 2}'):
        time.sleep(1)  # cortesia verso il server
        r = Fetcher.get(BASE + aa, impersonate='chrome', timeout=40)
        if r.status != 200:
            continue
        for v in r.html_content.split('class="item simple')[1:]:
            titolo = testo((re.search(r'<h3[^>]*>(.*?)</h3>', v, re.S) or ['', ''])[1])
            scade = testo((re.search(r'<p class="expire">(.*?)</p>', v, re.S) or ['', ''])[1])
            link = re.search(r'<p class="goto">\s*<a href="([^"]+)"', v)
            if not titolo or not link:
                continue
            schede += 1
            if 'aperto' not in scade.lower():
                continue
            time.sleep(1)
            corso = testo(Fetcher.get(link[1], impersonate='chrome', timeout=40).html_content)
            # la prima tornata non ancora scaduta
            date = sorted(d for d in (data(x) for x in re.findall(r'Scadenza:?\s*(\d{1,2}/\d{1,2}/20\d\d)', corso)) if d and d >= oggi)
            if not date:
                continue
            scadenza = date[0]
            tornata = re.search(r'Scadenza:?\s*' + re.escape('/'.join(reversed(scadenza.split('-')))) + r'.{0,40}?(Bando di ammissione[^|]{0,80}?tornata)', corso)
            out.append({
                'id': f'albo-{SLUG}-{aa}-{link[1].rstrip("/").rsplit("/", 1)[1][:80]}', 'fonte': 'Dottorati Unibo', 'ente': ENTE,
                'titolo': f'Dottorato di ricerca in {titolo}, A.A. {aa.replace("-", "/")}' + (f' ({tornata[1]})' if tornata else ''), 'scadenza': scadenza, 'url': link[1], 'urlFonte': BASE + aa,
                'extra': 'Dottorato di ricerca, bando di ammissione', 'tipoCerto': 'Dottorato',
            })
    if not schede:
        raise RuntimeError('Dottorati Unibo: nessuna scheda di corso, struttura cambiata?')
    return out
