"""Albo Roma Tre: uniroma3.traspare.com/albo (albo pretorio su Traspare, 5 avvisi per pagina, dal più recente).
Scadenza = fine pubblicazione: i bandi restano affissi fino al termine delle domande; finestre oltre 75 giorni sono pubblicità legale e si saltano."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'uniroma3'
ENTE = 'Università Roma Tre'
BASE = 'https://uniroma3.traspare.com'
# atti che non sono bandi aperti al pubblico (ricognizioni interne = solo personale in servizio)
ALTRO = re.compile(r'ricognizione interna|^decreto|^conferimento|^risultanze|revoca|verbale|discussione pubblica|avviso dei vincitori|diario|quesiti|vincitor|ammess|commission|graduatori|esito|elenco idonei|proroga termini', re.I)
BANDO = re.compile(r'\b(bando|avviso|selezion|procedura comparativa|incaric|borsa|borse|collaborazion|tutor|contratt|posto|posti|concorso|assegn)', re.I)


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=45)).isoformat()
    out, letti = [], 0
    for pagina in range(1, 31):  # shortcut: 5 avvisi per pagina, ~30 pagine coprono circa 45 giorni; se l'albo accelera, alzare il tetto
        p = Fetcher.get(f'{BASE}/albo?page={pagina}', impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Albo Roma Tre: HTTP {p.status}')
        voci = p.css('div.panel-public div.panel-body')
        ultimo = None
        for v in voci:
            a = v.css('h4.card__title a')
            if not a:
                continue
            letti += 1
            corpo = testo(v.html_content)
            m = re.search(r'Pubblicato:\s*dal (\S+)\s+al (\S+)', corpo)
            tip = re.search(r'Tipologia:\s*(.+?)\s+Pubblicato:', corpo)
            if not m:
                continue
            dal, al = data(m[1]), data(m[2])
            ultimo = dal
            titolo = testo(a[0].html_content)
            if not dal or not al or al < oggi or SCARTA.search(titolo) or ALTRO.search(titolo) or not BANDO.search(titolo):
                continue
            if (datetime.date.fromisoformat(al) - datetime.date.fromisoformat(dal)).days > 75:
                continue
            idd = re.search(r'/show_albo/(\d+)', a[0].attrib.get('href', ''))
            if not idd:
                continue
            dip = re.search(r'\|\s*(Dipartimento [^|]+)$', titolo)
            out.append({
                'id': f'albo-{SLUG}-{idd[1]}', 'fonte': 'Albo Roma Tre', 'ente': ENTE, 'titolo': titolo, 'scadenza': al,
                'pubblicato': dal, 'url': f'{BASE}/show_albo/{idd[1]}?albo=true', 'urlFonte': f'{BASE}/albo',
                'dipartimento': dip[1].strip() if dip else None,
                'extra': tip[1] if tip else '',
            })
        if not voci or (ultimo and ultimo < soglia):
            break
        time.sleep(0.4)
    if not letti:
        raise RuntimeError('Albo Roma Tre: nessun avviso letto, struttura cambiata?')
    return out
