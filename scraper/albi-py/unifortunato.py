"""Albo Università Telematica Giustino Fortunato: quattro pagine Elementor (professori e ricercatori, assegni di ricerca, borse di studio,
borse per attività di ricerca), ciascuna con le sezioni BANDI ATTIVI / BANDI SCADUTI e un accordion per decreto ("Decreto n. 22/26").
Ogni voce scrive "Scadenza 30 ottobre 2026 ore 12.00" e linka il PDF del bando ("Bando", "Scarica Bando", "Scarica il bando").
Docenti a contratto, e-tutor e personale TA passano da moduli Google di autocandidatura senza scadenza: non si leggono."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unifortunato'
ENTE = 'Università Telematica Giustino Fortunato'
PAGINE = ['https://www.unifortunato.eu/ateneo2/concorsi-e-bandi/professori-e-ricercatori', 'https://www.unifortunato.eu/assegni-di-ricerca/',
          'https://www.unifortunato.eu/bandi-di-studio/', 'https://www.unifortunato.eu/borse-di-studio-avente-ad-oggetto-attivita-di-ricerca/']
# voce = titolo dell'accordion + contenuto fino alla voce successiva (il contenuto ha a volte <div> annidati)
VOCE = re.compile(r'class="elementor-accordion-title"[^>]*>(.*?)</a>.*?class="elementor-tab-content[^"]*"[^>]*>(.*?)(?=elementor-accordion-item|$)', re.S)
LINK = re.compile(r'<a href="([^"]+\.pdf)"[^>]*>((?:(?!</a>).)*)</a>', re.S)


def raccogli(oggi):
    out, voci, visti = [], 0, set()
    for pagina in PAGINE:
        time.sleep(0.5)
        h = Fetcher.get(pagina, impersonate='chrome', timeout=30).html_content
        tipo = testo(re.search(r'<title>(.*?)</title>', h, re.S)[1]).split(' – ')[0] if '<title>' in h else ''
        for nome, corpo in VOCE.findall(h):
            voci += 1
            t = testo(corpo)
            m = re.search(r'scadenza\s*:?\s*(\d{1,2}\s+\w+\s+20\d\d|\d{1,2}/\d{1,2}/20\d\d)', t, re.I)
            scadenza = data(m[1]) if m else None
            a = next((l for l in LINK.finditer(corpo) if re.fullmatch(r'(?:Scarica\s+(?:il\s+)?)?Bando', testo(l[2]), re.I)), None)
            # il titolo è la frase del decreto: "Con Decreto Rettorale n. 36/2026 è stata indetta la selezione per ..."
            titolo = re.sub(r'^Con Decreto Rettorale[^è]*è stat[ao] indett[ao]\s*(?:la |il |per )?', '', t.split(' Scadenza')[0].split(' SCADENZA')[0], flags=re.I)
            if not scadenza or scadenza < oggi or not a or SCARTA.search(titolo):
                continue
            num = re.search(r'(\d+)\s*/\s*(\d{2,4})', testo(nome))
            if a[1] in visti:  # la stessa borsa sta in due pagine
                continue
            visti.add(a[1])
            out.append({
                'id': f'albo-{SLUG}-{num[2][-2:]}-{num[1]}' if num else f'albo-{SLUG}-{a[1].rsplit("/", 1)[-1][:-4][:80]}',
                'fonte': 'Albo Unifortunato', 'ente': ENTE, 'titolo': f'{titolo[:1].upper()}{titolo[1:]}'[:400], 'scadenza': scadenza,
                'url': a[1], 'urlFonte': pagina, 'extra': f'{tipo} · {testo(nome)}',
            })
    if not voci:
        raise RuntimeError('Albo Unifortunato: nessuna voce di accordion nelle pagine dei bandi, struttura cambiata?')
    return out
