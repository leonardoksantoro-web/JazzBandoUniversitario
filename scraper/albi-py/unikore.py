"""Albo Kore: uke.it/it/info-per/lavora-con-uke/<categoria> (sito Next.js: i bandi stanno nel payload RSC della pagina, non nell'HTML).
La scadenza vera è scritta nell'estratto ("Domanda di partecipazione entro le 12:00 del 25/09/2026"); `noticeEndDate` è la fine
pubblicazione (spesso un anno dopo) e non si usa. robots.txt chiede Crawl-delay: 2."""
import re, json, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unikore'
ENTE = 'Università Kore di Enna'
BASE = 'https://uke.it/it/info-per/lavora-con-uke/'
CATEGORIE = ['docenti-a-contratto', 'collaboratori-part-time-tutorato-it', 'altre-figure', 'professori-e-ricercatori',
             'ricercatori-a-tempo-determinato', 'professori-di-i-fascia', 'professori-di-ii-fascia']
# {"title":"...","slug":"...","excerpt":"...","databaseId":58523,"customFields":{...,"mainCategory":"Docenti a contratto",...}} (con le virgolette escapate)
CAMPO = r'\\"((?:(?!\\",\\").)*)\\"'  # contenuto di una stringa escapata, fino al prossimo \",\"
VOCE = re.compile(r'\{\\"title\\":' + CAMPO + r',\\"slug\\":\\"([^\\]+)\\",\\"excerpt\\":' + CAMPO + r',\\"databaseId\\":(\d+),\\"customFields\\":\{[^{}]*?\\"mainCategory\\":\\"([^\\]*)\\"')
SCAD = re.compile(r'(?:scadenza|entro).{0,40}?(\d{1,2}[/.]\d{1,2}[/.]20\d{2}|\d{1,2}\s+[a-z]+\s+20\d{2})', re.I)


def stringa(s):
    """Una stringa JSON escapata dentro il payload RSC -> testo."""
    return testo(json.loads('"' + s + '"').replace('\\n', ' '))


def raccogli(oggi):
    out, visti, totale = [], set(), 0
    for i, cat in enumerate(CATEGORIE):
        if i:
            time.sleep(2)  # Crawl-delay di robots.txt
        p = Fetcher.get(BASE + cat, impersonate='chrome', timeout=60)
        if p.status != 200:
            raise RuntimeError(f'Kore: HTTP {p.status} su {cat}')
        for m in VOCE.finditer(p.body.decode('utf-8', 'replace')):
            totale += 1
            titolo, slug, estratto, nid, categoria = stringa(m[1]), m[2], stringa(m[3]), m[4], m[5]
            sc = SCAD.search(estratto)
            scadenza = data(sc[1]) if sc else None
            if not scadenza or scadenza < oggi or nid in visti or SCARTA.search(titolo) or SCARTA.search(estratto):
                continue
            visti.add(nid)
            # i titoli sono spesso solo "Decreto Presidenziale n. 388/2026": l'oggetto sta nell'estratto
            completo = titolo if len(estratto) < 20 else f'{titolo} - {estratto[:250]}'
            b = {
                'id': f'albo-unikore-{nid}', 'fonte': 'Albo Kore', 'ente': ENTE, 'titolo': completo, 'scadenza': scadenza,
                'url': BASE + cat + '/' + slug, 'urlFonte': BASE + cat, 'extra': categoria,
            }
            ora = re.search(r'ore (\d{1,2})[:.](\d{2})|(\d{1,2})[:.](\d{2})\s+del', estratto)
            if ora:
                h, mi = (ora[1], ora[2]) if ora[1] else (ora[3], ora[4])
                b['ora'] = f'{int(h):02d}:{mi}'
            out.append(b)
    if not totale:
        raise RuntimeError('Kore: nessun bando letto dal payload, struttura cambiata?')
    return out
