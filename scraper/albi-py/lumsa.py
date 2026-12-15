"""Albo LUMSA: lumsa.it/it/tutti-i-bandi è un'app Angular senza elenco lato server; i bandi si prendono dalla sitemap (/it/bandi/, lastmod)
e la pagina di ogni bando, renderizzata lato server, ha "Tipologia bando", "Stato" e "Scadenza"."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'lumsa'
ENTE = 'Università LUMSA'


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=60)).isoformat()
    h = Fetcher.get('https://lumsa.it/sitemap.xml', impersonate='chrome', timeout=40).html_content
    voci = re.findall(r'<loc>(https://lumsa\.it/it/bandi/[^<]+)</loc><lastmod>([^<]+)</lastmod>', h)
    if not voci:
        raise RuntimeError('Albo LUMSA: nessun bando nella sitemap, struttura cambiata?')
    # shortcut: solo i 40 bandi modificati più di recente negli ultimi 60 giorni; un bando lungo mai ritoccato esce dalla finestra
    recenti = sorted((v for v in voci if v[1] >= soglia), key=lambda v: v[1], reverse=True)[:40]
    out = []
    for url, mod in recenti:
        time.sleep(0.4)
        p = Fetcher.get(url, impersonate='chrome', timeout=30)
        t = testo(p.html_content)
        m = re.search(r'Tipologia bando (.+?) Stato (\w+) Scadenza (\d{1,2} \w+ 20\d\d)', t)
        h1 = p.css('h1::text').get()
        # i bandi di enti esterni (premi, concorsi di altri) rilanciati dall'ateneo non sono LUMSA
        if not m or not h1 or m[2].lower() != 'aperto' or 'Altri enti' in m[1]:
            continue
        titolo, scadenza = testo(h1), data(m[3])
        if not scadenza or scadenza < oggi or SCARTA.search(titolo):
            continue
        corpo = t[m.end():]
        corpo = corpo[corpo.find(titolo) + len(titolo):] if titolo in corpo else corpo
        out.append({
            'id': f'albo-{SLUG}-{url.rsplit("/", 1)[1][:80]}', 'fonte': 'Albo LUMSA', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
            'url': url, 'urlFonte': 'https://lumsa.it/it/tutti-i-bandi',
            'extra': f'{m[1]} · {corpo.strip()[:300]}',
        })
    return out
