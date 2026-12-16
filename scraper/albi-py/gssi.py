"""Albo GSSI: www.gssi.it/communication/announcements (Joomla K2: bandi di dottorato, posizioni, premi; 20 per pagina, per data).
La scadenza è nel testo dell'annuncio (in inglese o italiano), altrimenti nel PDF allegato.
Il server non manda il certificato intermedio (GEANT TLS RSA 1, HARICA): la verifica TLS resta attiva
con un bundle certifi + quell'intermedio (certs/harica-geant-tls-rsa-1.pem, preso dall'AIA del certificato)."""
import re, time, pathlib, tempfile, datetime, certifi
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import scadenza_pdf

SLUG = 'gssi'
ENTE = 'Gran Sasso Science Institute'
BASE = 'https://www.gssi.it'
LISTA = BASE + '/communication/announcements'
INTERMEDIO = pathlib.Path(__file__).parent / 'certs' / 'harica-geant-tls-rsa-1.pem'
MESI_EN = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'], 1)}
EN = '|'.join(MESI_EN)
DATA_EN = rf'(?:({EN})\s+(\d{{1,2}}),?\s+(20\d{{2}})|(\d{{1,2}})\s+({EN})\s+(20\d{{2}}))'
DATA_IT = r'(\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*20\d{2}|\d{1,2}\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+20\d{2})'
CHIAVE = re.compile(r'(deadline|scadenz\w*|termine|entro|no later than|\bby\b|until)[^.]{0,120}?(' + DATA_EN + '|' + DATA_IT + ')', re.I)


def data_en(s):
    """'January 12, 2027' / '3 June 2026' -> '2027-01-12' (o None); il resto lo fa data()."""
    m = re.search(DATA_EN, s, re.I)
    if not m:
        return data(s.replace(' ', '') if re.search(r'\d[/.-]', s) else s)
    mese, giorno, anno = (m[1], m[2], m[3]) if m[1] else (m[5], m[4], m[6])
    return f'{anno}-{MESI_EN[mese.lower()]:02d}-{int(giorno):02d}'


def scadenza_testo(t):
    """La data più lontana tra quelle che seguono una frase di scadenza (o None)."""
    date = [d for d in (data_en(m[2]) for m in CHIAVE.finditer(t)) if d]
    return max(date) if date else None


def bundle():
    b = pathlib.Path(tempfile.gettempdir()) / 'jazzbando-ca-gssi.pem'
    b.write_text(certifi.contents() + '\n' + INTERMEDIO.read_text())
    return str(b)


def raccogli(oggi):
    ca = bundle()

    def get(url):
        time.sleep(0.5)  # cortesia verso il server
        p = Fetcher.get(url, impersonate='chrome', timeout=60, verify=ca)
        if p.status != 200:
            raise RuntimeError(f'Albo GSSI: HTTP {p.status} su {url}')
        return p

    # un bando resta aperto al massimo qualche mese: si guardano gli annunci dell'ultimo anno
    limite = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=365)).isoformat()
    out = []
    for start in range(0, 100, 20):
        p = get(LISTA + (f'?start={start}' if start else ''))
        voci = p.css('.catItemView')
        if not voci and not start:
            raise RuntimeError('Albo GSSI: nessun annuncio nella lista, struttura cambiata?')
        vecchi = False
        for v in voci:
            pubblicato = data_en(testo(' '.join(v.css('.catItemDateCreated::text').getall())))
            if pubblicato and pubblicato < limite:
                vecchi = True
                continue
            a = v.css('.catItemTitle a')
            if not a:
                continue
            titolo = testo(' '.join(a[0].css('::text').getall()))[:400]
            href = BASE + a[0].attrib['href']
            if SCARTA.search(titolo):
                continue
            pag = get(href)
            corpo = testo(' '.join(pag.css('.itemIntroText ::text, .itemFullText ::text').getall()))
            scad = scadenza_testo(corpo)
            if not scad:  # solo nel PDF del bando
                for pdf in pag.css('.itemAttachments a::attr(href)').getall():
                    scad = scadenza_pdf(BASE + pdf, verify=ca)
                    if scad:
                        break
            # una data oltre un anno dalla pubblicazione non è la scadenza delle domande (es. fine del corso nel PDF)
            fuori = pubblicato and scad and scad > (datetime.date.fromisoformat(pubblicato) + datetime.timedelta(days=365)).isoformat()
            if not scad or scad < oggi or fuori:
                continue
            num = re.search(r'/item/(\d+)', href)
            out.append({
                'id': f'albo-gssi-{num[1] if num else href.rsplit("/", 1)[-1][:120]}', 'fonte': 'Albo GSSI', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scad, 'url': href, 'urlFonte': LISTA,
                **({'pubblicato': pubblicato} if pubblicato else {}),
                'extra': corpo[:300],
            })
        if vecchi or f'start={start + 20}' not in p.html_content:
            break
    return out


assert scadenza_testo('attach the required documents by January 12, 2027, 3 pm') == '2027-01-12'
assert scadenza_testo('Deadline: preferably by 3 June 2026 See') == '2026-06-03'
assert scadenza_testo('Il termine ultimo per la presentazione delle domande è ore 24:00 del 25 settembre 2026.') == '2026-09-25'
