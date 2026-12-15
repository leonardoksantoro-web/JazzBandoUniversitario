"""Albo Unict: https://www.unict.it/content/bandi-concorsi — elenchi per categoria (tabella Data | Scadenza | Avviso): collaborazioni, tutor, part-time, ricerca, assegni, PTA."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unict'
ENTE = 'Università di Catania'
BASE = 'https://www.unict.it'
# percorso della categoria → testo per il classificatore del tipo
CATEGORIE = {
    'it/content/contratti-e-incarichi-di-insegnamento': 'Contratti e incarichi di insegnamento',
    'bandi/personale-altro/collaborazioni-esterne': 'Collaborazioni esterne, incarico di lavoro autonomo',
    'bandi/personale-altro/tutor': 'Tutor',
    'it/bandi/personale/tutor-qualificati': 'Tutor qualificati',
    'bandi/diritto-allo-studio/tutorato-junior': 'Tutorato junior',
    'bandi/diritto-allo-studio/studenti-part-time': 'Collaborazioni part-time studenti',
    'bandi/diritto-allo-studio/studenti-part-time-assistenza-studenti-disabili': 'Collaborazioni part-time studenti, disabilità e DSA',
    'bandi/ricerca/borse-di-ricerca': 'Borse di ricerca',
    'bandi/diritto-allo-studio/borse-di-studio': 'Borse di studio e per ricerca',
    'bandi/ricerca/contratti-di-ricerca': 'Contratti di ricerca',
    'bandi/ricerca/incarichi-post-doc': 'Incarichi post-doc',
    'bandi/ricerca/incarichi-di-ricerca': 'Incarichi di ricerca',
    'bandi/ricerca-e-trasferimento-tecnologico/assegni-di-ricerca-tipo-a': 'Assegni di ricerca',
    'bandi/ricerca-e-trasferimento-tecnologico/assegni-di-ricerca-tipo-b': 'Assegni di ricerca',
    'bandi/altri-bandi/bandi-unict': 'Altri bandi Unict',
}


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).isoformat()
    out, visti, totale = [], set(), 0
    for cat, nome in CATEGORIE.items():
        url_fonte = f'{BASE}/{cat}'
        for pagina in range(4):
            time.sleep(0.7)  # cortesia verso il server
            p = Fetcher.get(url_fonte + (f'?page={pagina}' if pagina else ''), impersonate='chrome', timeout=30)
            if p.status != 200:
                raise RuntimeError(f'Unict: HTTP {p.status} su {cat}')
            # due impaginazioni: vista Drupal (Data | Scadenza | Avviso) e tabella della ricerca (Data | Scadenza hh:mm | Oggetto, link ?k=<id>)
            righe = [r for r in p.css('table tr') if len(r.css('td')) >= 3 and r.css('a')]
            pubs = []
            for r in righe:
                td = r.css('td')
                a = r.css('a')[0]
                href = a.attrib.get('href', '').strip().replace(' ', '%20')  # alcuni link hanno spazi: '?k=4510 del 09/12/2026'
                titolo = testo(' '.join(a.css('::text').getall()))
                # le colonne cambiano (alcune viste hanno A.A. ed Esito): la prima data è la pubblicazione, la seconda la scadenza
                celle = [c for c in (testo(' '.join(t.css('::text').getall())) for t in td) if data(c)]
                if len(celle) < 2:
                    continue
                pub = data(celle[0])
                totale += 1
                if pub:
                    pubs.append(pub)
                sc = celle[1]
                scadenza = data(sc)
                ora = re.search(r'\b(\d{1,2}):(\d{2})\b', sc)
                if not href or not scadenza or scadenza < oggi or SCARTA.search(titolo) or href in visti:
                    continue
                visti.add(href)
                dip = re.search(r"(Dipartimento (?:di |dell'|della |del )[^,–(\"“]+?)(?=\s*[,–(\"“]|\s+-|$)", titolo)
                b = {
                    'id': 'albo-unict-' + re.sub(r'[^a-z0-9-]', '', re.sub(r'\?k=(\d+).*', r'-k\1', href.rstrip('/').split('/')[-1]).lower())[:150],
                    'fonte': 'Albo Unict', 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                    'url': BASE + href if href.startswith('/') else href, 'urlFonte': url_fonte, 'extra': nome,
                }
                if ora and ora[0] != '00:00':
                    b['ora'] = f'{int(ora[1]):02d}:{ora[2]}'
                if pub and pub <= oggi:
                    b['pubblicato'] = pub
                if dip:
                    b['dipartimento'] = dip[1].strip()
                out.append(b)
            # elenchi ordinati per pubblicazione decrescente: oltre ~3 mesi fa non ci sono più bandi aperti
            if not righe or f'page={pagina + 1}' not in p.body.decode('utf-8', 'replace') or (pubs and min(pubs) < soglia):
                break
    if not totale:
        raise RuntimeError('Unict: nessun bando letto, struttura cambiata?')
    return out
