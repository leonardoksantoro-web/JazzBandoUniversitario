"""Albo Sant'Anna: www.santannapisa.it/it/cerca-selezioni e /it/cerca-concorsi con status=expiring (solo i bandi con domande aperte,
5 per pagina in ordine di scadenza), una categoria alla volta perché la categoria dice il tipo meglio del titolo."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'santanna'
ENTE = "Scuola Superiore Sant'Anna"
BASE = 'https://www.santannapisa.it'
CATEGORIE = {
    'cerca-selezioni': {
        'personale_docente_e_ricercatore': 'Selezioni per personale docente', 'selezioni_ricercatori_a_temp_determinato': 'Ricercatori a tempo determinato',
        'contratto_di_ricerca': 'Contratti di ricerca', 'incarichi_post_doc': 'Incarichi post doc', 'incarichi_di_ricerca_selezione': 'Incarichi di ricerca',
        'incarichi_di_ricerca_interesse': 'Incarichi di ricerca - manifestazione di interesse', 'assegni_di_ricerca': 'Assegni di ricerca',
        'incarichi_di_insegnamento': 'Incarichi di insegnamento', 'selezioni_personale_tecnico_amm': 'Personale tecnico-amministrativo',
        'selezioni_personale_tecnologo': 'Tecnologo', 'avvisi_mobilita': 'Avvisi di mobilità', 'incarichi_esterni': 'Incarichi esterni di collaborazione',
    },
    'cerca-concorsi': {'borse': 'Borse di studio post laurea'},
}


def raccogli(oggi):
    out, totale = [], 0
    for vista, cats in CATEGORIE.items():
        for cat, nome in cats.items():
            urlFonte = f'{BASE}/it/{vista}?categories%5B0%5D={cat}&status=expiring'
            for pagina in range(20):
                time.sleep(1.5)  # cortesia: con pause brevi il sito risponde 403 dopo una decina di richieste
                p = Fetcher.get(f'{urlFonte}&page={pagina}', impersonate='chrome', timeout=40)
                if p.status != 200:
                    raise RuntimeError(f"Sant'Anna: HTTP {p.status}")
                for r in p.css('.view-content .views-row'):
                    a = r.css('.sa-card__title a')
                    if not a:
                        continue
                    totale += 1
                    titolo = testo(a[0].get_all_text())
                    at = r.css('.sa-card__attachment')
                    scadenza = data(testo(at[0].get_all_text())) if at else None
                    if not scadenza or scadenza < oggi or SCARTA.search(titolo):
                        continue
                    href = a[0].attrib['href'].strip()
                    out.append({
                        'id': 'albo-santanna-' + re.sub(r'[^a-z0-9-]', '', href.rstrip('/').split('/')[-1].lower().replace('%20', ''))[:150],
                        'fonte': "Albo Sant'Anna", 'ente': ENTE, 'titolo': titolo, 'scadenza': scadenza,
                        'url': BASE + href.replace(' ', '%20'), 'urlFonte': urlFonte, 'extra': nome,
                    })
                if not p.css('a[rel="next"]'):
                    break
    if not totale:
        raise RuntimeError("Sant'Anna: nessun bando letto, struttura cambiata?")
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
