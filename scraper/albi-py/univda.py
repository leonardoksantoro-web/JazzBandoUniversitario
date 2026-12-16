"""Albo Università della Valle d'Aosta: "Bandi, avvisi e appalti" è un tipo di contenuto WordPress (bandi_avvisi_appalti) con lo stato
(tassonomia stato_bando, "Attivo" = 689) e la tipologia. L'elenco dei bandi attivi si legge dall'API REST pubblica, la scadenza dalla pagina
del bando ("Data e ora di scadenza 24 Novembre 2026, 12:00"). L'albo Titulus non serve: affigge tutto per 60 giorni e la fine non è la scadenza."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'univda'
ENTE = "Università della Valle d'Aosta"
API = 'https://www.univda.it/wp-json/wp/v2/bandi_avvisi_appalti?stato_bando=689&per_page=100&_fields=id,link,title,date,class_list'
FONTE = 'https://www.univda.it/ateneo/bandi-avvisi-e-appalti/'
NO_BANDI = ('albo-fornitori', 'elenco-esperti-organi')  # elenchi aperti senza scadenza, o gare


def raccogli(oggi):
    r = Fetcher.get(API, impersonate='chrome', timeout=30)
    if r.status != 200:
        raise RuntimeError(f'Albo Univda: HTTP {r.status} dall\'API dei bandi')
    voci = r.json()
    if not voci:
        raise RuntimeError('Albo Univda: nessun bando attivo dall\'API, tassonomia cambiata?')
    out = []
    for v in voci:
        tipologia = next((c.split('-', 1)[1] for c in v.get('class_list', []) if c.startswith('tipologia_bando-')), '')
        titolo = testo(v['title']['rendered'])
        if tipologia in NO_BANDI or SCARTA.search(titolo):
            continue
        time.sleep(0.5)
        h = testo(Fetcher.get(v['link'], impersonate='chrome', timeout=30).html_content)
        m = re.search(r'Data e ora di scadenza\s+(\d{1,2} \w+ 20\d\d)', h)
        scadenza = data(m[1]) if m else None
        if not scadenza or scadenza < oggi:
            continue
        out.append({
            'id': f'albo-{SLUG}-{v["id"]}', 'fonte': 'Albo Univda', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
            'pubblicato': v['date'][:10], 'url': v['link'], 'urlFonte': FONTE, 'extra': tipologia.replace('-', ' '),
        })
    return out
