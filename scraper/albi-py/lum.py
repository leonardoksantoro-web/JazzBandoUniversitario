"""Albo LUM Giuseppe Degennaro: lum.it/elenco-concorsi/ carica l'elenco via admin-ajax (action filtra_concorsi, stato=aperto, paginato).
La scadenza è quasi sempre solo nel PDF del decreto di indizione (scansione): si legge con _pdf.scadenza_pdf e OCR locale, prima dal testo dei dettagli se c'è."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import scadenza_pdf

SLUG = 'lum'
ENTE = 'Università LUM Giuseppe Degennaro'
FONTE = 'https://www.lum.it/elenco-concorsi/'
# "entro il 27 dicembre 2026" nei dettagli
ENTRO = re.compile(r'entro (?:e non oltre )?(?:il )?(\d{1,2}[ /.-]\w+[ /.-]20\d\d)', re.I)


def raccogli(oggi):
    out, voci, pdf = [], [], 0
    for pagina in range(1, 6):
        p = Fetcher.post('https://www.lum.it/wp-admin/admin-ajax.php', impersonate='chrome', timeout=30,
                         data={'action': 'filtra_concorsi', 'paged': str(pagina), 'stato': 'aperto', 'dipartimento': '', 'ruolo': ''})
        if p.status != 200:
            raise RuntimeError(f'Albo LUM: HTTP {p.status} alla pagina {pagina}')
        nuove = p.css('div.single_conc')
        voci += nuove
        if not p.css(f'.page-numbers[data-page="{pagina + 1}"]'):
            break
        time.sleep(0.4)
    if not voci:
        raise RuntimeError('Albo LUM: nessun concorso aperto letto, struttura cambiata?')
    for v in voci:
        titolo = testo(v.css('h4.red')[0].get_all_text() if v.css('h4.red') else '')
        if not titolo or SCARTA.search(titolo):
            continue
        dettagli = testo(v.css('div.collapse')[0].get_all_text()) if v.css('div.collapse') else ''
        link = [(a.attrib.get('href', ''), testo(a.get_all_text())) for a in v.css('.box_stato_conc a')]
        bando = next((h for h, t in link if h.lower().endswith('.pdf') and re.search(r'indizione|bando|D\.?P\.?', t, re.I)), None) \
            or next((h for h, t in link if h.lower().endswith('.pdf')), None)
        m = ENTRO.search(dettagli)
        scadenza = data(m[1]) if m else None
        if not scadenza and bando and pdf < 40:
            pdf += 1
            time.sleep(0.5)
            scadenza = scadenza_pdf(bando, ocr=True)  # decreti scansionati: OCR locale, esito in cache
        if not scadenza or scadenza < oggi:
            continue
        cid = re.search(r'\d+', v.css('div.desc_concorso')[0].attrib.get('id', '')) if v.css('div.desc_concorso') else None
        dip = re.search(r'Dipartimento (.+?) (?:Tipologia|Numero|Gruppo|$)', dettagli)
        out.append({
            'id': f'albo-{SLUG}-{cid[0] if cid else v.attrib.get("data-titolo", "")[:80]}', 'fonte': 'Albo LUM', 'ente': ENTE,
            'titolo': titolo[:400], 'scadenza': scadenza, 'url': bando or FONTE, 'urlFonte': FONTE,
            **({'dipartimento': dip[1][:100]} if dip else {}), 'extra': dettagli[:300],
        })
    return out
