"""Albo UniBZ: www.unibz.it/it/home/position-calls (reclutamento personale accademico, una lista per tipo di posizione, ordinata per scadenza).
I tipi arrivano da organism-ajax/2033 (il widget della pagina "Lavora con noi"); il personale amministrativo da organism-ajax/5840."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unibz'
ENTE = 'Libera Università di Bolzano'
# tipo di posizione del menu -> tipo del sito (le descrizioni dei contratti di didattica sono solo il nome del corso)
TIPO = [(r'didattica', 'Docenza a contratto'), (r'post-doc', 'Post-doc'), (r'borse', 'Borsa di ricerca'), (r'contratto di ricerca', 'Contratto di ricerca'),
        (r'incarico di ricerca|incaricati', 'Incarico di ricerca'), (r'assegno', 'Assegno di ricerca'), (r'RTT|RTD|ricercator', 'Ricercatore (RTT/RTD)'),
        (r'tecnolog', 'Tecnologo'), (r'professor', 'Professore')]
LISTA = 'https://www.unibz.it/it/home/position-calls/positions-for-academic-staff'


def get(url):
    time.sleep(0.5)  # cortesia verso il server
    p = Fetcher.get(url, impersonate='chrome', timeout=60)
    if p.status != 200:
        raise RuntimeError(f'Albo UniBZ: HTTP {p.status} su {url}')
    return p


def raccogli(oggi):
    menu = get('https://www.unibz.it/organism-ajax/2033?l=it_IT')
    gruppi = {}
    for a in menu.css('a'):
        g = re.search(r'group=(\d+)', a.attrib.get('href', ''))
        if g and g[1] not in gruppi:
            gruppi[g[1]] = testo(' '.join(a.css('::text').getall()))
    if not gruppi:
        raise RuntimeError('Albo UniBZ: nessun tipo di posizione nel menu, struttura cambiata?')
    anni = {oggi[:4]} | ({str(int(oggi[:4]) - 1)} if oggi[5:7] <= '02' else set())  # l'anno del filtro è quello di pubblicazione
    out, visti = [], set()
    for g, nome in gruppi.items():
        if 'abilitazione' in nome.lower():
            continue
        for anno in anni:
            for pagina in range(10):
                p = get(f'{LISTA}?group={g}&year={anno}' + (f'&page={pagina}' if pagina else ''))
                aperti = 0
                for art in p.css('article'):
                    scad = data(' '.join(art.css('p.u-fw-bold::text').getall()))
                    a = art.css('h2 a')
                    if not scad or not a or scad < oggi:
                        continue
                    aperti += 1
                    href = 'https://www.unibz.it' + a[0].attrib.get('href', '').split('?')[0]
                    num = re.search(r'/(\d+)-[^/]*$', href)
                    materia = testo(' '.join(a[0].css('::text').getall()))
                    descr = testo(' '.join(art.css('.typography ::text').getall()))
                    titolo = (f'{materia} – {descr}' if descr and len(descr) < 120 else descr or materia)[:400]
                    if SCARTA.search(titolo) or href in visti:
                        continue
                    visti.add(href)
                    tipo = 'Didattica integrativa' if materia.lower().startswith('collaborazione didattica') else next((t for r, t in TIPO if re.search(r, nome, re.I)), None)
                    out.append({
                        'id': f'albo-unibz-{num[1] if num else href.rsplit("/", 1)[-1][:120]}', 'fonte': 'Albo UniBZ', 'ente': ENTE,
                        'titolo': titolo, 'scadenza': scad, 'url': href, 'urlFonte': f'{LISTA}?group={g}&year={anno}',
                        'extra': f'{nome} · {materia} · ' + testo(' '.join(art.css('h4::text').getall())),
                        **({'tipoCerto': tipo} if tipo else {}),
                    })
                # liste ordinate per scadenza decrescente: pagina senza bandi aperti = fine
                if not aperti or f'page={pagina + 1}' not in p.html_content:
                    break
    # personale tecnico-amministrativo: un widget a parte, di solito "nessuna posizione vacante"
    pta = get('https://www.unibz.it/organism-ajax/5840?l=it_IT')
    for a in pta.css('a'):
        blocco = testo(' '.join(a.xpath('ancestor::*[self::article or self::li or self::div][1]//text()').getall()))
        scad = data(re.search(r'scadenz\w*(.{0,30})', blocco, re.I)[1]) if re.search(r'scadenz\w*', blocco, re.I) else None
        href = a.attrib.get('href', '')
        if not scad or scad < oggi or not href:
            continue
        href = href if href.startswith('http') else 'https://www.unibz.it' + href
        if href in visti:
            continue
        visti.add(href)
        out.append({'id': 'albo-unibz-pta-' + re.sub(r'\W+', '-', href.rsplit('/', 1)[-1])[:120], 'fonte': 'Albo UniBZ', 'ente': ENTE,
                    'titolo': testo(' '.join(a.css('::text').getall()))[:400] or blocco[:200], 'scadenza': scad, 'url': href,
                    'urlFonte': 'https://www.unibz.it/it/home/position-calls/positions-for-administrative-staff', 'extra': 'Personale tecnico-amministrativo'})
    return out
