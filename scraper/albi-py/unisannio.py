"""Albo Sannio: unisannio.it/it/amministrazione/albo-online/concorsi/<sezione> (Drupal): tabelle numero, titolo, data inizio, data fine;
la scadenza sta nella scheda della procedura: "Scadenza candidature: 5 dicembre 2026" se c'è, altrimenti la "Data scadenza" del primo avviso
(che però a volte è la fine dell'affissione: oltre 75 giorni dall'inizio si scarta)."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unisannio'
ENTE = 'Università del Sannio'
B = 'https://www.unisannio.it'
SEZIONI = {'collaborazioni': 'Collaborazioni', 'personale-docente': 'Personale docente e ricercatore',
           'personale-non-docente': 'Personale tecnico-amministrativo', 'studenti': 'Studenti: borse e collaborazioni'}


def raccogli(oggi):
    d0 = datetime.date.fromisoformat(oggi)
    soglia = (d0 - datetime.timedelta(days=60)).isoformat()
    voci, letti = [], 0
    for sez, nome in SEZIONI.items():
        p = Fetcher.get(f'{B}/it/amministrazione/albo-online/concorsi/{sez}', impersonate='chrome', timeout=30)
        if p.status != 200:
            raise RuntimeError(f'Albo Sannio: HTTP {p.status} su {sez}')
        for r in p.css('tr'):
            td, a = r.css('td'), r.css('a::attr(href)').getall()
            if len(td) < 3 or not a:
                continue
            letti += 1
            titolo, inizio = testo(td[1].get_all_text()), data(testo(td[2].get_all_text()))
            if inizio and inizio >= soglia and not SCARTA.search(titolo) and not re.search(r'mobilit. interna', titolo, re.I):
                voci.append((a[0], titolo, inizio, nome, f'{B}/it/amministrazione/albo-online/concorsi/{sez}'))
        time.sleep(0.4)
    if not letti:
        raise RuntimeError('Albo Sannio: nessuna procedura letta, struttura cambiata?')
    out = []
    for href, titolo, inizio, nome, fonte in voci[:40]:
        time.sleep(0.4)
        t = testo(Fetcher.get(B + href, impersonate='chrome', timeout=30).html_content)
        m = re.search(r'Scadenz[ae] (?:delle )?candidature:?\s*(.{0,30})', t, re.I)
        scadenza = data(m[1]) if m else None
        if not scadenza:
            m = re.search(r'Data scadenza \w+,? (\d{1,2} \w+,? 20\d\d)', t)
            s = data(m[1].replace(',', '')) if m else None
            if s and (datetime.date.fromisoformat(s) - datetime.date.fromisoformat(inizio)).days <= 75:
                scadenza = s
        # l'ultimo avviso della scheda dice a che punto è la procedura: graduatoria o esito = chiusa
        tit = re.search(r'Titolo avviso (.{10,400}?)(?: È indetta| E\' indetta| Numero |$)', t)
        if not scadenza or scadenza < oggi or (tit and re.search(r'graduatori|esito|approvazione (degli )?atti|nomina', tit[1], re.I)):
            continue
        out.append({
            'id': f'albo-{SLUG}-{href.rstrip("/").rsplit("/", 1)[1]}', 'fonte': 'Albo Sannio', 'ente': ENTE,
            'titolo': titolo, 'scadenza': scadenza, 'pubblicato': inizio,
            'url': B + href, 'urlFonte': fonte, 'extra': nome,
        })
    return out
