"""Dottorati Unito: www.dottorato.unito.it (CampusNet), la home ha nel menu un link per bando ("Bando Secondo - XLII Ciclo", "Bando INPS"...).
Ogni pagina di bando scrive la scadenza in inglese ("Call for Applications deadline: 15 December 2026 at 12:00 PM").
Si saltano le voci marcate "(chiuso)" e quelle dei cicli più vecchi di due anni (pagine d'archivio)."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import testo, SCARTA

SLUG = 'unito-dottorato'
ENTE = 'Università di Torino'
BASE = 'https://www.dottorato.unito.it'
HOME = BASE + '/do/home.pl'
MESI_EN = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'], 1)}
SCADENZA = re.compile(r'deadline:?\s*(\d{1,2})(?:st|nd|rd|th)?\s+(' + '|'.join(MESI_EN) + r'),?\s+(20\d\d)', re.I)
ROMANI = {'I': 1, 'V': 5, 'X': 10, 'L': 50}


def ciclo(doc):
    """'Bando_Secondo_XLII_Ciclo.html' -> 42 (0 se il nome non dice il ciclo)."""
    m = re.search(r'_([XLVI]+)_ciclo', doc, re.I)
    r = m[1].upper() if m else ''
    return sum(-ROMANI[c] if ROMANI.get(r[i + 1:i + 2], 0) > ROMANI[c] else ROMANI[c] for i, c in enumerate(r))


assert ciclo('Bando_Secondo_XLII_Ciclo.html') == 42 and ciclo('Bando_XXXIX_ciclo_-_Ulteriori_borse.html') == 39 and ciclo('Bando_INPS.html') == 0


def raccogli(oggi):
    h = Fetcher.get(HOME, impersonate='chrome', timeout=30).html_content
    voci = {d: testo(t) for d, t in re.findall(r'href="/do/home\.pl/View\?doc=(Bando[^"]+\.html)"[^>]*>([^<]+)', h)}
    if not voci:
        raise RuntimeError('Dottorati Unito: nessun bando nel menu, struttura cambiata?')
    # il ciclo che parte nell'anno accademico in corso: XLII per il 2026/27 (ciclo = anno - 1984)
    attuale = datetime.date.fromisoformat(oggi).year - 1984
    out = []
    for doc, nome in sorted(voci.items()):
        n = ciclo(doc)
        if 'chiuso' in nome.lower() or (n and n < attuale - 1):
            continue
        time.sleep(1)  # cortesia verso il server
        url = f'{HOME}/View?doc={doc}'
        p = Fetcher.get(url, impersonate='chrome', timeout=30).html_content
        t = testo(re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', p, flags=re.S))
        m = SCADENZA.search(t)
        if not m:
            continue
        scadenza = f'{m[3]}-{MESI_EN[m[2].lower()]:02d}-{int(m[1]):02d}'
        titolo = f'Dottorato di ricerca, {nome}'
        if scadenza < oggi or SCARTA.search(titolo):
            continue
        out.append({
            'id': f'albo-{SLUG}-' + re.sub(r'[^a-z0-9]+', '-', doc[:-5].lower()).strip('-'), 'fonte': 'Dottorati Unito', 'ente': ENTE,
            'titolo': titolo[:300], 'scadenza': scadenza, 'url': url, 'urlFonte': HOME, 'extra': f'Dottorato di ricerca, {nome}',
            'tipoCerto': 'Dottorato',
        })
    return out
