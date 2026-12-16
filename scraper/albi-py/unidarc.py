"""Albo Università per Stranieri Dante Alighieri (unidarc.it/bandi-concorsi/): elenco Elementor paginato con titolo, data di pubblicazione,
categoria e PDF allegati; la scadenza è solo nel PDF del bando (il primo allegato). Bandi RTT e concorsi PTA dicono "30 giorni dalla GU": senza data, si saltano."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import testo_pdf, DATA

SLUG = 'unidarc'
ENTE = 'Università per Stranieri Dante Alighieri'
FONTE = 'https://www.unidarc.it/bandi-concorsi/'
# più stretta di _pdf.CHIAVE: qui "entro il" da solo è quasi sempre la fine della mobilità o del contratto, non la scadenza delle domande
FORTE = re.compile(r'(scadenz\w*|entro e non oltre|termine (?:perentorio )?(?:per la presentazione|di presentazione)|chiusura ordinaria|(?:presentat|trasmess|inviat|pervenir)\w*[^.]{0,60}?(?:entro|fino al))[^.]{0,120}?' + DATA, re.I | re.S)
# atti che non sono bandi aperti a candidature
NO = re.compile(r'verbale|graduatori|esiti?\b|commission|immobile|proroga|rettifica|errata corrige|revoca|integrazione', re.I)


def scadenza(url):
    t = re.sub(r'\s+', ' ', testo_pdf(url, pagine=8))
    m = FORTE.search(t)
    return data(re.sub(r'\s*([/.-])\s*', r'\1', m[2])) if m else None


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=90)).isoformat()
    out, voci, pdf = [], 0, 0
    for pagina in range(1, 5):
        p = Fetcher.get(FONTE + (f'page/{pagina}/' if pagina > 1 else ''), impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Albo Unida: HTTP {p.status} alla pagina {pagina}')
        vecchi = 0
        for v in p.css('div.elementor-post__text'):
            voci += 1
            h3 = v.css('h3')
            titolo = testo(h3[0].get_all_text()) if h3 else ''
            info = [testo(s.get_all_text()) for s in v.css('.elementor-icon-list-text')]
            pubblicato = data(info[0]) if info else None
            pdfs = [a.attrib.get('href', '') for a in v.css('a[href$=".pdf"]')]
            if not pubblicato or pubblicato < soglia:
                vecchi += 1
                continue
            if not titolo or not pdfs or SCARTA.search(titolo) or NO.search(titolo) or pdf >= 40:
                continue
            pdf += 1
            time.sleep(0.5)
            s = scadenza(pdfs[0])
            if not s or s < oggi:
                continue
            out.append({
                'id': f'albo-{SLUG}-{pdfs[0].rsplit("/", 1)[-1][:-4][:80]}', 'fonte': 'Albo Unida', 'ente': ENTE, 'titolo': titolo, 'scadenza': s,
                'pubblicato': pubblicato, 'url': pdfs[0], 'urlFonte': FONTE, 'extra': info[1] if len(info) > 1 else '',
            })
        if vecchi:  # l'elenco è in ordine di pubblicazione: oltre la finestra non serve andare avanti
            break
        time.sleep(0.5)
    if not voci:
        raise RuntimeError('Albo Unida: nessuna voce letta, struttura cambiata?')
    return out
