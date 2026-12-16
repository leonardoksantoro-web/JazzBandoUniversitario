"""Albo Università Telematica Guglielmo Marconi: unimarconi.it/bandi-e-concorsi/ mostra 5 bandi (un plugin WordPress) e carica gli altri
con admin-ajax (action load_more_bandi, nonce nella pagina), in ordine di scadenza decrescente. Ogni bando è una <section id="bando-N">
con titolo (h4), descrizione, "Scadenza: gg/mm/aaaa" e i documenti su bandieconcorsi.unimarconi.it (il primo è il bando).
Ci si ferma alla prima pagina che contiene un bando già scaduto."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unimarconi'
ENTE = 'Università Telematica Guglielmo Marconi'
PAGINA = 'https://www.unimarconi.it/bandi-e-concorsi/'
AJAX = 'https://www.unimarconi.it/wp-admin/admin-ajax.php'
SEZIONE = re.compile(r'<section[^>]*id="bando-(\d+)"[^>]*>(.*?)</section>', re.S)


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=30).html_content
    nonce = re.search(r'unimarconi_bandi_ajax = \{[^}]*"nonce":"(\w+)"', h)
    sezioni = SEZIONE.findall(h)
    if not sezioni or not nonce:
        raise RuntimeError('Albo Marconi: nessun bando o nonce nella pagina, plugin cambiato?')
    out, pagina = [], 1
    while True:
        scaduti = 0
        for bid, s in sezioni:
            m = re.search(r'class="scadenza[^"]*">.*?<span>([^<]+)</span>', s, re.S)
            scadenza = data(m[1]) if m else None
            if not scadenza or scadenza < oggi:
                scaduti += 1
                continue
            titolo = testo(re.search(r'<h4[^>]*>(.*?)</h4>', s, re.S)[1])
            desc = re.search(r'<div class="mb-3">(.*?)</div>', s, re.S)
            a = re.search(r'<a href="([^"]+)"[^>]*>\s*(?:<i[^>]*></i>)?\s*(?:Bando|Avviso|Call)\b', s)
            a = a or re.search(r'<a href="([^"]+)"', s)  # senza un documento "Bando" il primo allegato
            if SCARTA.search(titolo):
                continue
            out.append({
                'id': f'albo-{SLUG}-{bid}', 'fonte': 'Albo Marconi', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
                'url': a[1] if a else PAGINA, 'urlFonte': PAGINA, 'extra': testo(desc[1])[:300] if desc else '',
            })
        if scaduti or pagina >= 10:
            return out
        pagina += 1
        time.sleep(0.5)
        r = Fetcher.post(AJAX, impersonate='chrome', timeout=30, data={'action': 'load_more_bandi', 'nonce': nonce[1], 'page': str(pagina),
                                                                       'limit': '5', 'category': '', 'show_inactive': 'true'})
        j = r.json() if r.status == 200 else {}
        if not j.get('success'):
            raise RuntimeError(f'Albo Marconi: load_more_bandi fallito alla pagina {pagina} (HTTP {r.status})')
        sezioni = SEZIONE.findall(j['data']['html'])
