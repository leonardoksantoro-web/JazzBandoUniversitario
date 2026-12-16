"""Dottorati Polito: la pagina "Bando di concorso" del dottorato ha il PDF del bando del ciclo e una tabella per sessione
(Sessione di candidatura | Data apertura | Data chiusura | Avvio corso). Un bando per sessione non ancora chiusa:
il bando è già pubblicato, quindi una sessione futura entra con la data di apertura nel titolo."""
import re
from scrapling.fetchers import Fetcher
from _comune import data, testo

SLUG = 'polito-dottorato'
ENTE = 'Politecnico di Torino'
BASE = 'https://www.polito.it'
PAGINA = BASE + '/didattica/dottorato-di-ricerca/ammissione-al-dottorato/ammissione/bando-di-concorso'


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=40).html_content
    i = h.find('Sessione di candidatura')
    if i < 0:
        raise RuntimeError('Dottorati Polito: nessuna tabella delle sessioni, struttura cambiata?')
    tabella = h[i:h.find('</table>', i)]
    pdf = re.search(r'href="([^"]+\.pdf)"[^>]*>(?:\s*<strong>)?([^<]*ciclo[^<]*)', h[:i]) or re.search(r'href="([^"]+\.pdf)"', h[:i])
    ciclo = re.search(r'(\d{2})\s*°\s*ciclo', pdf[2] if pdf and pdf.lastindex > 1 else h[:i])
    nome = f'{ciclo[1]}° ciclo' if ciclo else ''
    url = (BASE + pdf[1] if pdf[1].startswith('/') else pdf[1]) if pdf else PAGINA
    out = []
    for riga in re.findall(r'<tr>(.*?)</tr>', tabella, re.S):
        td = [testo(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', riga, re.S)]
        if len(td) < 3 or not data(td[2]):
            continue
        apertura, scadenza = data(td[1]), data(td[2])
        if scadenza < oggi:
            continue
        ora = re.search(r'ore (\d{1,2}) ?PM', td[2])
        titolo = f'Bando di concorso per l\'ammissione ai corsi di dottorato {nome}, {td[0].lower()} sessione'.replace('  ', ' ')
        if apertura and apertura > oggi:
            titolo += f' (candidature dal {td[1]})'
        b = {
            'id': f'albo-{SLUG}-{ciclo[1] if ciclo else "x"}-{td[0].lower()}', 'fonte': 'Dottorati Polito', 'ente': ENTE,
            'titolo': titolo, 'scadenza': scadenza, 'url': url, 'urlFonte': PAGINA,
            'extra': f'Dottorato di ricerca, sessione {td[0].lower()}: apertura {td[1]}, chiusura {td[2]}, avvio corso {td[3] if len(td) > 3 else ""}',
            'tipoCerto': 'Dottorato',
        }
        if ora:
            b['ora'] = f'{int(ora[1]) + 12:02d}:00'
        out.append(b)
    return out
