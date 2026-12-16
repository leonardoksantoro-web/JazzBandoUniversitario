"""Albo UniCamillus: "Lavora con noi" ha due pagine Elementor, Bandi per Docenti e Bandi per Ricercatori, divise in BANDI APERTI e BANDI CHIUSI.
Ogni riquadro (h3 "> Tipo") contiene uno o più blocchi di testo che iniziano con "Scadenza: gg/mm/aaaa" e linkano il PDF del decreto ("DR 546/2026").
I blocchi senza data ("Scadenza: Bando aperto", liste di idonei) si saltano; le offerte per lo staff non hanno scadenza."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicamillus'
ENTE = 'UniCamillus'
PAGINE = ['https://unicamillus.org/lavora-con-noi/bandi-docenti/', 'https://unicamillus.org/lavora-con-noi/bandi-ricercatori/']


def raccogli(oggi):
    out, scadenze = [], 0
    for pagina in PAGINE:
        time.sleep(0.5)
        h = Fetcher.get(pagina, impersonate='chrome', timeout=30).html_content
        sezione = ''
        for p in re.split(r'(<h3[^>]*>.*?</h3>|<div class="elementor-element[^"]*elementor-widget-text-editor)', h, flags=re.S):
            if p.startswith('<h3'):
                sezione = testo(p).lstrip('> ')
                continue
            corpo = p[:p.find('elementor-widget-divider')] if 'elementor-widget-divider' in p else p
            t = testo(corpo[corpo.find('>') + 1:])
            m = re.match(r'Scadenza:\s*(\d{1,2}/\d{1,2}/20\d\d)\s*(.*)', t)
            if not m:
                continue
            scadenze += 1
            scadenza = data(m[1])
            pdf = re.search(r'Scarica[^<]{0,30}<a href="([^"]+\.pdf)[^"]*"[^>]*>\s*([^<]*)<', corpo)
            titolo = re.split(r'\s(?:Scarica|Di cui al Decreto|Bandit[oa] con)', m[2])[0].strip(' –-')
            # "A vviso" e simili: la pagina spezza la prima parola tra due tag
            titolo = re.sub(r'^(\w) (\w)', r'\1\2', titolo)
            if not scadenza or scadenza < oggi or not pdf or SCARTA.search(titolo):
                continue
            num = re.search(r'(\d+)\s*/\s*(20\d\d)', pdf[2])
            out.append({
                'id': f'albo-{SLUG}-{num[2]}-{num[1]}' if num else f'albo-{SLUG}-{pdf[1].rsplit("/", 1)[-1][:-4][:80]}',
                'fonte': 'Albo UniCamillus', 'ente': ENTE, 'titolo': titolo[:400], 'scadenza': scadenza,
                'url': pdf[1], 'urlFonte': pagina, 'extra': f'{sezione} · {t[:300]}',
            })
    if not scadenze:
        raise RuntimeError('Albo UniCamillus: nessun "Scadenza:" nelle pagine dei bandi, struttura cambiata?')
    return out
