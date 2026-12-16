"""Albo LIUC: la pagina "Ufficio Concorsi" è solo un indice; i bandi stanno nelle sottopagine per tipo (/ufficio-concorsi/<tipo>/).
Ogni selezione è un blocco di "<p><strong>titolo</strong></p>" seguito da "(Data di pubblicazione ... – Termine per la presentazione delle domande ...)"
e dai link ai PDF (il primo è il bando). La scadenza è scritta nella pagina, quindi i PDF (spesso scansioni) non servono."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'liuc'
ENTE = 'LIUC Università Cattaneo'
INDICE = 'https://www.liuc.it/ufficio-concorsi/'


def raccogli(oggi):
    h = Fetcher.get(INDICE, impersonate='chrome', timeout=30).html_content
    pagine = sorted({u for u in re.findall(r'href="(https://www\.liuc\.it/ufficio-concorsi/[^"#?]+/)"', h) if 'bandi-chiusi' not in u})
    if not pagine:
        raise RuntimeError('Albo LIUC: nessuna sottopagina in Ufficio Concorsi, struttura cambiata?')
    out, termini = [], 0
    for pagina in pagine:
        time.sleep(0.4)
        h = Fetcher.get(pagina, impersonate='chrome', timeout=30).html_content
        corpo = h[h.find('page-int-main-content'):h.find('<footer')]
        tipo = testo(re.search(r'<title>(.*?)</title>', h, re.S)[1]).split(' - ')[0] if '<title>' in h else ''
        for blocco in corpo.split('</ul>'):  # ogni selezione finisce con l'elenco dei suoi PDF
            t = re.sub(r'(\d)\s*[°º]', r'\1', testo(blocco))
            m = re.search(r'Termine per la presentazione delle domande:?\s*([^)–-]+)', t, re.I)
            if not m:
                continue
            termini += 1
            scadenza = data(m[1])
            titolo = ' – '.join(testo(x) for x in re.findall(r'<p><strong>(.*?)</strong></p>', blocco, re.S))
            pdf = re.search(r'href="(https://www\.liuc\.it/wp-content/uploads/[^"]+\.pdf)"', blocco[blocco.rfind('<ul'):])
            if not scadenza or scadenza < oggi or not pdf or not titolo or SCARTA.search(titolo):
                continue
            pub = re.search(r'(?:Data di pubblicazione|Pubblicato[^0-9]*)\s*(\d[^–-]+)', t)
            out.append({
                'id': f'albo-{SLUG}-{pdf[1].rsplit("/", 1)[1][:-4][:80]}', 'fonte': 'Albo LIUC', 'ente': ENTE,
                'titolo': titolo[:300], 'scadenza': scadenza, 'url': pdf[1], 'urlFonte': pagina,
                'pubblicato': data(pub[1]) if pub else '', 'extra': f'{tipo} · {t[:300]}',
            })
    if not termini:
        raise RuntimeError('Albo LIUC: nessun "Termine per la presentazione" nelle sottopagine, struttura cambiata?')
    return out
