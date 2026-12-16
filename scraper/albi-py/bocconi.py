"""Albo Bocconi: il portale careers (Oracle) non dà date, ma il Job Market accademico jobmarket.unibocconi.eu sì.
Tre elenchi in HTML, una riga <tr id="N"> per posizione con "Publication"/"G.U." e "Deadline" (gg/mm/aaaa):
  /          faculty (Assistant/Associate/Full Professor, junior e senior)
  ?type=r    ricercatori post-doc (art. 22 L. 240/2010)
  ?type=c    contratti di collaborazione su progetti di ricerca
La scadenza è nella pagina, quindi i PDF "Position Details" non servono. Gli ID sono unici su tutto il Job Market."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'bocconi'
ENTE = 'Università Bocconi'
BASE = 'https://jobmarket.unibocconi.eu/'
ELENCHI = [('', ''), ('?type=r', 'Ricercatore post-doc'), ('?type=c', 'Contratto di collaborazione alla ricerca')]


def raccogli(oggi):
    out, visti, righe_tot = [], set(), 0
    for q, tipo in ELENCHI:
        time.sleep(0.5)
        h = Fetcher.get(BASE + q, impersonate='chrome', timeout=40).html_content
        # i contratti di collaborazione hanno il progetto in una riga <em> subito prima della posizione
        righe = re.findall(r'(?:<em>([^<]*)</em></td>\s*</tr>\s*)?<tr id="(\d+)">([\s\S]*?)</tr>', h)
        righe_tot += len(righe)
        for progetto, id_, r in righe:
            # le celle con link sono i PDF "Position Details", non descrizione
            celle = [testo(c) if '<a ' not in c or i < 2 else '' for i, c in enumerate(re.findall(r'<td[^>]*>([\s\S]*?)</td>', r))]
            scad = re.search(r'Deadline\W*(\d{1,2}/\d{1,2}/20\d\d)', celle[0] if celle else '')
            scadenza = data(scad[1]) if scad else None
            if not scadenza or scadenza < oggi or id_ in visti:
                continue
            visti.add(id_)
            pub = re.search(r'(?:Publication|G\.U\.[^0-9/]*\d+)\W*(\d{1,2}/\d{1,2}/20\d\d)', celle[0])
            posizione = celle[1] if len(celle) > 1 else ''
            descr = celle[2].strip() if len(celle) > 2 else ''
            titolo = ' – '.join(x for x in [tipo, testo(progetto), posizione, descr] if x)
            if not titolo or SCARTA.search(titolo):
                continue
            # tipi di legge, come li scrive il portale MUR (serve alla deduplica)
            if q == '?type=r':
                tipo_certo = 'Contratto di ricerca'
            elif q == '?type=c' and re.search(r'22-?TER', titolo, re.I):
                tipo_certo = 'Incarico di ricerca'
            elif q == '' and re.search(r'assistant professor', titolo, re.I):
                tipo_certo = 'Ricercatore (RTT/RTD)'
            else:
                tipo_certo = None
            out.append({
                'id': f'albo-{SLUG}-{id_}', 'fonte': 'Albo Bocconi', 'ente': ENTE, 'titolo': titolo[:300],
                'scadenza': scadenza, 'url': f'{BASE}?id={id_}', 'urlFonte': BASE + q,
                'pubblicato': data(pub[1]) if pub else '', 'extra': 'Job Market Bocconi',
                **({'tipoCerto': tipo_certo} if tipo_certo else {}),
            })
    if not righe_tot:
        raise RuntimeError('Albo Bocconi: nessuna riga nel Job Market, struttura cambiata?')
    return out
