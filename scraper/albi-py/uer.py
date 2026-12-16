"""Albo Università Europea di Roma: uer.it/ateneo/concorsi-e-bandi/ è un indice di sottopagine per tipo (docenti a contratto, professori,
RTT, tutor, procedure valutative, manifestazioni di interesse, borse). In ogni sottopagina ogni procedura ha il link al PDF "Bando D.R. n. ..."
e una riga "Scadenza bando: gg/mm/aaaa" (prima o dopo il link, a volte nello stesso paragrafo): si abbina ogni scadenza al link "Bando" più vicino.
Si saltano le prove abilitanti da psicologo e il bando INPS (non sono selezioni dell'ateneo)."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'uer'
ENTE = 'Università Europea di Roma'
INDICE = 'https://www.uer.it/ateneo/concorsi-e-bandi/'
SCADENZA = re.compile(r'scadenza\s+(?:del\s+)?bando\s*:?\s*(?:</strong>\s*)?(?:il\s+)?(\d{1,2}[./]\d{1,2}[./]20\d\d|\d{1,2}\s+\w+\s+20\d\d)', re.I)
BANDO = re.compile(r'<a href="([^"]+\.pdf)"[^>]*>([^<]*)</a>', re.I)


def raccogli(oggi):
    h = Fetcher.get(INDICE, impersonate='chrome', timeout=30).html_content
    pagine = sorted({u for u in re.findall(r'href="(https://www\.uer\.it/ateneo/concorsi-e-bandi/[^"#?]+/)"', h)
                     if not re.search(r'prova-pratica|bando-inps', u)})
    if not pagine:
        raise RuntimeError('Albo UER: nessuna sottopagina in Concorsi e Bandi, struttura cambiata?')
    out, scadenze = [], 0
    for pagina in pagine:
        time.sleep(0.5)
        h = Fetcher.get(pagina, impersonate='chrome', timeout=30).html_content
        tipo = testo(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)[1]) if '<h1' in h else ''
        corpo = h[h.find('brxe-post-content'):h.find('</main>')]
        # link "Bando": nel testo del link, subito prima ("Bando <a>D.R. 89/25</a>") o subito dopo ("<a>D.R. 350/26</a> – Bando ..."); mai nomine, rettifiche, verbali
        bandi = [(m.start(), m[1], testo(m[2])) for m in BANDO.finditer(corpo)
                 if re.search(r'\bbando\b', m[2], re.I) or re.search(r'\bbando\s*$', testo(corpo[max(0, m.start() - 20):m.start()]), re.I)
                 or re.match(r'\s*[–-]\s*bando\b', testo(corpo[m.end():m.end() + 30]), re.I)
                 and not re.search(r'nomina|rettifica|approvazione|verbal', m[2], re.I)]
        for s in SCADENZA.finditer(corpo):
            scadenze += 1
            scadenza = data(s[1].replace('.', '/'))
            if not scadenza or scadenza < oggi or not bandi:
                continue
            pos, url, link = min(bandi, key=lambda b: abs(b[0] - s.start()))
            # il paragrafo del link dice cosa si bandisce; l'h3 precedente, quando c'è, è più chiaro
            par = testo(corpo[corpo.rfind('<p', 0, pos):corpo.find('</p>', pos)])
            h3 = re.findall(r'<h[34][^>]*>(.*?)</h[34]>', corpo[:min(pos, s.start())], re.S)
            titolo = testo(h3[-1]) if h3 and len(par) < 80 else par
            titolo = f'{tipo}: {titolo}' if len(titolo) < 80 else titolo
            if SCARTA.search(titolo):
                continue
            num = re.search(r'(\d+)\s*/\s*(\d\d)\b', link)
            out.append({
                'id': f'albo-{SLUG}-{num[2]}-{num[1]}' if num else f'albo-{SLUG}-{url.rsplit("/", 1)[-1][:-4][:80]}',
                'fonte': 'Albo UER', 'ente': ENTE, 'titolo': f'{titolo} ({link})'[:400] if link not in titolo else titolo[:400],
                'scadenza': scadenza, 'url': url if url.startswith('http') else 'https://www.uer.it' + url, 'urlFonte': pagina, 'extra': tipo,
            })
    if not scadenze:
        raise RuntimeError('Albo UER: nessuna "Scadenza bando" nelle sottopagine, struttura cambiata?')
    return out
