"""Albo UniCa: sezioni "Bandi di concorso" di web.unica.it — lavoro autonomo, insegnamento e tutorato, incarichi di ricerca, borse di ricerca.
Concorsi docenti/PTA/assegni stanno su PICA e personale.unica.it: non qui."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unica'
ENTE = 'Università di Cagliari'
BASE = 'https://web.unica.it'
# pagina → testo per il classificatore del tipo
SEZIONI = {
    'ateneo_s14_ss1': 'Selezioni per contratti di lavoro autonomo',
    'ateneo_s14_ss2': 'Selezioni per incarichi di insegnamento e tutorato',
    'ateneo_incarichi_ricerca': 'Selezioni per incarichi di ricerca',
    'laureati_s07_ss01': 'Selezioni per borse di ricerca',
}


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).isoformat()
    out, visti, totale = [], set(), 0
    for sez, nome in SEZIONI.items():
        url_fonte = f'{BASE}/unica/it/{sez}.page'
        for pagina in range(1, 6):
            time.sleep(0.7)  # cortesia verso il server
            p = Fetcher.get(url_fonte + (f'?frame1_item={pagina}' if pagina > 1 else ''), impersonate='chrome', timeout=30)
            if p.status != 200:
                raise RuntimeError(f'UniCa: HTTP {p.status} su {sez}')
            html = p.body.decode('utf-8', 'replace')
            # le voci sono <article> con titolo <h4>, data di pubblicazione e allegati (non c'è una pagina di dettaglio)
            voci = [v for v in html.split('<article>')[1:] if '<h4>' in v]
            ultima = ''
            for v in voci:
                totale += 1
                titolo = testo(re.search(r'<h4>(.*?)</h4>', v, re.S)[1])
                corpo = testo(v)
                pub = re.search(r'<div class="data">([^<]+)', v) or re.search(r'Data pubblicazione:\s*(\d{1,2} \w+ 20\d{2})', corpo)
                pub = data(pub[1]) if pub else None
                ultima = pub or ultima
                sc = re.search(r'scadenza[^0-9]{0,30}(\d{1,2}(?:/\d{1,2}/| \w+ )20\d{2})', corpo, re.I)
                scadenza = data(sc[1]) if sc else None
                allegato = re.search(r'href="(/unica/protected/[^"]+)"', v)
                if not scadenza or scadenza < oggi or not allegato or SCARTA.search(titolo):
                    continue
                doc = re.search(r'/ref/(DOC\d+)', allegato[1])
                chiave = doc[1] if doc else allegato[1].strip('/').split('/')[2]
                if chiave in visti:
                    continue
                visti.add(chiave)
                ora = re.search(r'scadenza[^0-9]{0,30}\d{1,2}(?:/\d{1,2}/| \w+ )20\d{2}\s*(?:ore|h)\s*(\d{1,2})[:.](\d{2})', corpo, re.I)
                dip = re.match(r'(Dipartimento (?:di |dell[a’\']? ?)[^-–]+?)\s+[-–]', titolo)
                b = {
                    'id': f'albo-unica-{chiave}', 'fonte': 'Albo UniCa', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                    'url': BASE + allegato[1], 'urlFonte': url_fonte,
                    'extra': (nome + ' · ' + corpo[len(titolo):][:300]).strip(),
                }
                if pub and pub <= oggi:
                    b['pubblicato'] = pub
                if ora:
                    b['ora'] = f'{int(ora[1]):02d}:{ora[2]}'
                if dip:
                    b['dipartimento'] = dip[1].strip()
                out.append(b)
            # elenco ordinato per pubblicazione decrescente: ci si ferma quando si arriva a ~3 mesi fa
            if not voci or f'frame1_item={pagina + 1}' not in html or (ultima and ultima < soglia):
                break
    if not totale:
        raise RuntimeError('UniCa: nessun bando letto, struttura cambiata?')
    return out
