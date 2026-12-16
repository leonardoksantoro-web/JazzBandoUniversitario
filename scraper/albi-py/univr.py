"""Albo UniVR: www.univr.it/it/albo-ufficiale (portlet Liferay, solo atti attivi, 26 per pagina) con data pubblicazione e data scadenza.
Filtri sugli oggetti condivisi con gli albi Titulus (unibg.py)."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import testo, data, SCARTA
from _titulus_viewer import NO, BANDO, PREFISSO

SLUG = 'univr'
ENTE = 'Università di Verona'
BASE = 'https://www.univr.it/it/albo-ufficiale?p_p_id=it_univr_aolux_portlet_albo_AlboPortlet&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_it_univr_aolux_portlet_albo_AlboPortlet_nonAttivo=off&_it_univr_aolux_portlet_albo_AlboPortlet_page='
MESI = {m: i for i, m in enumerate(['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'], 1)}


def giorno(s):
    """'15-feb-2027' -> '2027-02-15'"""
    m = re.search(r'(\d{1,2})-([a-z]{3})-(20\d{2})', s or '', re.I)
    return f'{m[3]}-{MESI[m[2].lower()]:02d}-{int(m[1]):02d}' if m and m[2].lower() in MESI else None


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for pagina in range(1, 21):
        if pagina > 1:
            time.sleep(0.7)  # cortesia verso il server
        p = Fetcher.get(BASE + str(pagina), impersonate='chrome', timeout=60)
        if p.status != 200:
            raise RuntimeError(f'Albo UniVR: HTTP {p.status}')
        carte = p.css('div.card-record')
        totale += len(carte)
        for c in carte:
            a = c.css('div.card-record-title a')
            if not a:
                continue
            grezzo = testo(a[0].attrib.get('title') or ' '.join(a[0].css('::text').getall()))
            titolo = PREFISSO.sub('', re.sub(r'^(albo )?rep(ertorio)?\b[^–]{0,90}?\s[-–]\s+', '', grezzo, flags=re.I)).strip(' -–')
            if not titolo or SCARTA.search(titolo) or NO.search(grezzo) or not BANDO.search(grezzo):
                continue
            det = testo(' '.join(c.css('div.card-record-dettagli ::text').getall()))
            inizio = giorno(det.split('scadenza')[0]) if 'scadenza' in det else None
            fine = giorno(det.split('scadenza')[-1]) if 'scadenza' in det else None
            nel = re.search(r'scadenz\w*(.{0,40})', grezzo, re.I)
            if nel and data(nel[1]):
                fine = data(nel[1])
            elif fine and inizio and (datetime.date.fromisoformat(fine) - datetime.date.fromisoformat(inizio)).days > 75:
                continue  # shortcut: affissioni lunghe = pubblicità legale, non una scadenza (come gli albi Titulus)
            if not fine or fine < oggi:
                continue
            href = a[0].attrib.get('href', '')
            m = re.search(r'allegatialbo(\d+)', href)
            chiave = m[1] if m else re.sub(r'\W', '', grezzo[:40])
            if chiave in visti or not href.startswith('http'):
                continue
            visti.add(chiave)
            out.append({
                'id': f'albo-univr-{chiave}', 'fonte': 'Albo UniVR', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': fine,
                'pubblicato': inizio, 'url': href.replace('http://', 'https://'), 'urlFonte': 'https://www.univr.it/it/albo-ufficiale',
            })
        if not carte or f'AlboPortlet_page={pagina + 1}&' not in p.html_content:
            break
    if not totale:
        raise RuntimeError('Albo UniVR: nessun atto letto, struttura cambiata?')
    return out
