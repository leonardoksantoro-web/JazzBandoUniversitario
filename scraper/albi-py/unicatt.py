"""Albo Università Cattolica: "Concorsi aperti" su ricerca.unicatt.it rimanda solo alle due sedi su progetti.unicatt.it
(Milano-Brescia-Piacenza-Cremona e Roma), pagine in HTML lato server con una sottopagina per tipo (contratti di ricerca,
post-doc, RTT, chiamate, incarichi...). Ogni procedura è "[Decreto rettorale ...] <a>Procedura di valutazione</a> ...
SCADENZA <data> [(D.R. ...)]": il bando è l'ultimo PDF prima della scadenza.
Gli "Annunci posizioni aperte" (inRecruiting) sono personale tecnico-amministrativo senza scadenza: non si leggono."""
import re, time
from urllib.parse import unquote
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA, MESI

SLUG = 'unicatt'
ENTE = 'Università Cattolica del Sacro Cuore'
BASE = 'https://progetti.unicatt.it/'
SEDI = ['progetti-ateneo-concorsi-milano-brescia-piacenza-e-cremona', 'progetti-ateneo-concorsi-roma']
SALTA = re.compile(r'contatti|riferimenti|abilitazione|assegni-di-ricerca-online|assegni-post-dottorato|copertura-discipline')
SCAD = re.compile(r'scadenza(?:<[^>]+>|\s|:|ore\s*[\d.:]+|del)*(\d{1,2}\s*/\s*\d{1,2}\s*/\s*20\d\d|\d{1,2}°?\s+(?:' + '|'.join(MESI) + r')\s+20\d\d)', re.I)
PDF = re.compile(r'href="([^"]+\.pdf)"', re.I)


def raccogli(oggi):
    sottopagine = []
    for sede in SEDI:
        time.sleep(0.4)
        h = Fetcher.get(BASE + sede, impersonate='chrome', timeout=30).html_content
        sottopagine += [l for l in re.findall(r'<li><a title="[^"]*" href="(progetti-ateneo-[^"#]+)#content"', h) if not SALTA.search(l)]
    sottopagine = list(dict.fromkeys(sottopagine))[:36]  # tetto: 2 sedi + 36 sottopagine per giro
    if not sottopagine:
        raise RuntimeError('Albo Cattolica: nessuna sottopagina dei concorsi, struttura cambiata?')
    out, visti = [], set()
    for pagina in sottopagine:
        time.sleep(0.4)
        h = Fetcher.get(BASE + pagina, impersonate='chrome', timeout=30).html_content
        corpo = h[h.find('page_title'):h.find('class="sidebar"')]
        tipo = testo(corpo[corpo.find('>') + 1:corpo.find('</h2>')])
        inizio = 0
        for m in SCAD.finditer(corpo):
            pezzo, inizio = corpo[inizio:m.start()], m.end()
            s = m[1]
            scadenza = data(re.sub(r'\s', '', s) if '/' in s else s.replace('°', ''))
            if not scadenza or scadenza < oggi:
                continue
            if re.search(r'data\s*$', testo(corpo[max(0, m.start() - 40):m.start()]), re.I):
                # "Data scadenza: ..." (incarichi di insegnamento): qui il bando viene DOPO la data
                seguito = corpo[m.end():m.end() + 3000]
                link = PDF.search(seguito)
                if not link:
                    continue
                titolo, dr = testo(seguito[:seguito.find('</p>', link.start())]), None
            else:
                pdf = list(PDF.finditer(pezzo))
                if not pdf:
                    continue
                link = pdf[-1]
                # il titolo parte dal paragrafo del link al bando, più il "Decreto rettorale" che lo precede se c'è
                p = max(pezzo.rfind('<p', 0, link.start()), pezzo.rfind('<li', 0, link.start()), 0)
                dr = re.search(r'Decreto rettorale[^<]{0,200}', testo(pezzo[max(pezzo.rfind('<hr', 0, p), pezzo.rfind('</ul>', 0, p), 0):p]), re.I)
                titolo = testo(pezzo[p:])
            dopo = re.match(r'\s*(?:</?\w+[^>]*>\s*)*\(([^)]{0,80})\)', corpo[m.end():])
            if not titolo or SCARTA.search(titolo):
                continue
            url = link[1] if link[1].startswith('http') else BASE + link[1]
            chiave = re.sub(r'[^a-z0-9]+', '-', unquote(link[1]).lower().removeprefix('progetti-ateneo-')[:-4]).strip('-')[:70]
            if chiave in visti:
                chiave += '-' + scadenza
            visti.add(chiave)
            out.append({
                'id': f'albo-{SLUG}-{chiave}', 'fonte': 'Albo Cattolica', 'ente': ENTE, 'titolo': f'{tipo}: {titolo}'[:300],
                'scadenza': scadenza, 'url': url.replace(' ', '%20'), 'urlFonte': BASE + pagina,
                'extra': ' · '.join(x for x in [tipo, dr[0] if dr else '', dopo[1] if dopo else ''] if x)[:300],
            })
    return out
