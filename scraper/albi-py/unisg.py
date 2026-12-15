"""Albo UNISG (Pollenzo): www.unisg.it/wp-json/wp/v2 (WordPress REST), tipi "pvc-unisg" (procedure di valutazione comparativa: professori, RTT)
e "assegni-di-ricerca". Scadenza scritta nel testo ("Scadenza domande: 25/09/2023"). Volume basso: spesso zero bandi aperti."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unisg'
ENTE = 'Università di Scienze Gastronomiche'
TIPI = {'pvc-unisg': 'Procedure di valutazione comparativa', 'assegni-di-ricerca': 'Assegni di ricerca'}


def raccogli(oggi):
    out = []
    for tipo, nome in TIPI.items():
        time.sleep(0.5)  # cortesia verso il server
        p = Fetcher.get(f'https://www.unisg.it/wp-json/wp/v2/{tipo}?per_page=20&_fields=id,date,link,title,content', impersonate='chrome', timeout=60)
        post = p.json() if p.status == 200 else None
        if not isinstance(post, list) or not post:
            raise RuntimeError(f'Albo UNISG: risposta REST inattesa su {tipo} (HTTP {p.status})')
        for x in post:
            corpo = testo(x.get('content', {}).get('rendered'))
            m = re.search(r'scadenz\w*[^0-9]{0,30}(.{0,25})', corpo, re.I)
            scadenza = data(m[1]) if m else None
            titolo = testo(x.get('title', {}).get('rendered'))
            # il titolo è solo il numero di decreto ("DR 604/2025"): la prima frase del testo dice di cosa si tratta
            frase = re.split(r'\s{2,}|(?<=\.)\s', corpo)[0][:300] if corpo else ''
            if not scadenza or scadenza < oggi or SCARTA.search(frase or titolo):
                continue
            out.append({
                'id': f'albo-unisg-{x["id"]}', 'fonte': 'Albo UNISG', 'ente': ENTE, 'titolo': f'{titolo} – {frase}'.strip(' –')[:400],
                'scadenza': scadenza, 'pubblicato': str(x.get('date', ''))[:10] or None, 'url': x['link'],
                'urlFonte': 'https://www.unisg.it/docenti-ricerca/concorsi-bandi/', 'extra': f'{nome} · {corpo[:300]}',
            })
    return out
