"""Albo Unife: titulus-uniferrara.cineca.it/albo/ (albo ufficiale Titulus di Cineca, una tabella con tutto ciò che è in pubblicazione).
Colonne: numero, data, richiedente (struttura), oggetto (link al PDF), inizio e fine pubblicazione, tipologia / ambito.
`titulus()` serve anche agli altri atenei con l'albo Titulus (sns.py lo importa da qui)."""
import re, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unife'
ENTE = 'Università di Ferrara'

SCAD = re.compile(r'scadenz\w*.{0,80}?(\d{1,2}[/.-]\d{1,2}[/.-]20\d{2}|\d{1,2}\s+[a-z]+\s+20\d{2})', re.I | re.S)
# atti che seguono un bando, scritti anche dopo "DR:" o "Avviso"
DOPO = re.compile(r'rettific|nomina\b|commission[ei] giudicatric|approvazione (degli )?atti|discussione pubblica|calendario|graduatori|\besit[oi]\b|ammess[ie] |esami di stato|convocazione|revoca|annullament|\belezion', re.I)
# ...e l'oggetto deve parlare di una selezione (fuori avvisi di servizio, decreti, comunicazioni)
BANDO = re.compile(r'\b(bando|bandi|avviso|selezion|procedura|incaric|borsa|borse|collaborazion|tutor|contratt|posto|posti|assegn|concorso|ammission)', re.I)
# tipologie dell'albo che contengono bandi: "BANDI E AVVISI / ...", "Bandi / Ambito1", "Avvisi / ...", "STUDENTI E LAUREATI / Master ... - Bando"
CAT = re.compile(r'^(bandi|avvisi)|\bbando\b', re.I)


def titulus(host, slug, ente, fonte, oggi):
    """Bandi aperti dall'albo Titulus `https://<host>/albo/`. Scadenza: scritta nell'oggetto se c'è; altrimenti la fine
    pubblicazione, ma solo se l'affissione dura al massimo 45 giorni (l'albo ritira il bando alla scadenza delle domande).
    shortcut: le affissioni lunghe (pubblicità legale di 6-12 mesi) senza scadenza nell'oggetto si saltano: la data sta solo nel PDF."""
    url = f'https://{host}/albo/'
    p = Fetcher.get(url, impersonate='chrome', timeout=90)
    if p.status != 200:
        raise RuntimeError(f'{fonte}: HTTP {p.status}')
    righe = [r for r in p.css('tr') if len(r.css('td')) == 7]
    if len(righe) < 2:
        raise RuntimeError(f'{fonte}: tabella dell\'albo vuota, struttura cambiata?')
    out = []
    for r in righe:
        td = r.css('td')
        cat = testo(td[6].get_all_text())
        a = td[3].css('a')
        if not CAT.search(cat) or not a:
            continue
        titolo = testo(a[0].get_all_text())
        if SCARTA.search(titolo) or DOPO.search(titolo[:120]) or not BANDO.search(titolo):
            continue
        inizio, fine = data(testo(td[4].get_all_text())), data(testo(td[5].get_all_text()))
        m = SCAD.search(titolo)
        scadenza = data(m[1]) if m else None
        if not scadenza and inizio and fine and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days <= 45:
            scadenza = fine
        if not scadenza or scadenza < oggi:
            continue
        href = a[0].attrib['href']
        file = re.search(r'files%2F(\d+)', href)
        strutt = testo(td[2].get_all_text())
        out.append({
            'id': f'albo-{slug}-' + (file[1] if file else testo(td[0].get_all_text()) + '-' + (inizio or '')),
            'fonte': fonte, 'ente': ente, 'titolo': titolo[:400], 'scadenza': scadenza,
            'url': url + href if not href.startswith('http') else href, 'pubblicato': inizio, 'urlFonte': url,
            'dipartimento': (re.sub(r'^.*? - [A-Z]+ - ', '', strutt) or None) if re.search(r'dipartiment', strutt, re.I) else None,
            'extra': cat,
        })
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]


def raccogli(oggi):
    return titulus('titulus-uniferrara.cineca.it', SLUG, ENTE, 'Albo Unife', oggi)
