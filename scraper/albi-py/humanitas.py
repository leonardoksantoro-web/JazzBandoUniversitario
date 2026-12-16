"""Albo Humanitas University: la pagina "Lavora con noi" ha una sezione per tipo (h2) e un riquadro per procedura,
con l'etichetta "Bando aperto"/"Bando chiuso", il link al PDF del bando e di solito la scadenza nel testo.
Se il riquadro aperto non scrive la scadenza, la si legge dal PDF del bando (tetto di 40 PDF)."""
import re, html, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import scadenza_pdf

SLUG = 'humanitas'
ENTE = 'Humanitas University'
PAGINA = 'https://www.hunimed.eu/it/lavora-con-noi/'
DATA = r'(\d{1,2}/\d{1,2}/20\d\d|\d{1,2}\s+\w+\s+20\d\d)'


def raccogli(oggi):
    h = Fetcher.get(PAGINA, impersonate='chrome', timeout=30).html_content
    parti = re.split(r'(<h2[^>]*>.*?</h2>|<div class="wp-block-hunimed-notices-block)', h, flags=re.S)
    if h.count('wp-block-hunimed-notices-block') < 3:
        raise RuntimeError('Albo Humanitas: nessun riquadro di bando in "Lavora con noi", struttura cambiata?')
    out, sezione, pdf_letti = [], '', 0
    for p in parti:
        if p.startswith('<h2'):
            sezione = testo(p)
            continue
        if 'Bando aperto' not in p:
            continue
        # tag tolti senza spazi: la pagina spezza le date ("07/01/202</strong>7")
        piatto = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', p)))
        m = re.search(r'(?:termine per la presentazione|fino alle|entro|scadenza)[^.]{0,80}?' + DATA, piatto, re.I)
        pdf = re.search(r'href="(https://www\.hunimed\.eu/wp-content/uploads/[^"]+\.pdf)"', p)
        if not pdf:
            continue
        scadenza = data(m[1]) if m else None
        if not scadenza and pdf_letti < 40:
            pdf_letti += 1
            time.sleep(0.5)
            scadenza = scadenza_pdf(pdf[1])
        corpo = testo(p[p.find('>') + 1:])
        corpo = corpo.split('Bando aperto')[0].strip()
        titolo = f'{sezione}: {corpo}' if sezione else corpo
        if not scadenza or scadenza < oggi or SCARTA.search(corpo):
            continue
        profilo = re.search(r'Profilo\s+(\w)', corpo)
        num = re.search(r'D\.R\.\s*(?:n\.\s*)?(\d+)/(20\d\d)', corpo)
        chiave = f'{num[2]}-{num[1]}' if num else pdf[1].rsplit('/', 1)[1][:-4][:60]
        out.append({
            'id': f'albo-{SLUG}-{chiave}{"-" + profilo[1].lower() if profilo else ""}', 'fonte': 'Albo Humanitas', 'ente': ENTE,
            'titolo': titolo[:300], 'scadenza': scadenza, 'url': pdf[1], 'urlFonte': PAGINA, 'extra': sezione,
        })
    return out
