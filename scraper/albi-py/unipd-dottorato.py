"""Dottorati Unipd: la pagina "Dottorati di ricerca: bandi e graduatorie" ha un riquadro per bando (ciclo ordinario, "ulteriori posti",
PhDs at Risk, borse CSC...) che porta alla pagina del bando; lì c'è "Scadenza per la presentazione della domanda: 26 agosto 2026, ore 13"
(o "Termine per la presentazione delle domande: ..."). Le pagine sono Next.js e pesano 1-3 MB: si saltano archivio e cicli vecchi."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unipd-dottorato'
ENTE = 'Università di Padova'
BASE = 'https://www.unipd.it'
INDICE = BASE + '/dottorato/bandi-graduatorie'
SCAD = re.compile(r'(?:Scadenza|Termine) per la presentazione dell[ae] domand[ae]\s*:?\s*(\d{1,2}/\d{1,2}/20\d\d|\d{1,2}\s+\w+\s+20\d\d)', re.I)


def raccogli(oggi):
    h = Fetcher.get(INDICE, impersonate='chrome', timeout=40).html_content
    pagine = sorted(set(re.findall(r'href="(/dottorat(?:o/|i-)[a-z0-9-]+)"', h)) - {'/dottorato/archivio-dottorati', '/dottorato/bandi-graduatorie'})
    if not pagine:
        raise RuntimeError('Dottorati Unipd: nessun bando in "bandi e graduatorie", struttura cambiata?')
    # il ciclo dell'anno accademico in corso: 42 per il 2026/27; i link ai cicli più vecchi (".../dottorati-41-ciclo") restano per archivio
    attuale = datetime.date.fromisoformat(oggi).year - 1984
    out = []
    for percorso in pagine:
        n = re.search(r'-(\d{2})(?:-|[a-z]|$)', percorso)
        if n and int(n[1]) < attuale:
            continue
        time.sleep(1)  # cortesia verso il server
        url = BASE + percorso
        p = Fetcher.get(url, impersonate='chrome', timeout=40).html_content
        t = testo(re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', p, flags=re.S))
        m = SCAD.search(t)
        scadenza = data(m[1]) if m else None
        titolo = testo((re.search(r'<h1[^>]*>(.*?)</h1>', p, re.S) or ['', ''])[1])
        if not scadenza or scadenza < oggi or not titolo or SCARTA.search(titolo):
            continue
        out.append({
            'id': f'albo-{SLUG}-{percorso.rsplit("/", 1)[1]}', 'fonte': 'Dottorati Unipd', 'ente': ENTE,
            'titolo': titolo[:300], 'scadenza': scadenza, 'url': url, 'urlFonte': INDICE, 'extra': 'Dottorato di ricerca', 'tipoCerto': 'Dottorato',
        })
    return out
