"""Dipartimenti Vanvitelli: i siti dei dipartimenti (Joomla, pagine "Altri Bandi" e "Bandi per Incarichi di Ricerca") incorporano
il portale condiviso pubblicazioni.unicampania.it/trasparenza/bandi?struttura_id=<id>: borse di ricerca, incarichi di ricerca,
lavoro autonomo, supplenze e contratti d'insegnamento, tutorato. L'albo Titulus d'ateneo (unicampania.py) ne riporta pochissimi.
Ogni procedura è un elenco con "Oggetto:", "Data di pubblicazione:", i PDF (il primo è il bando) e "Scadenza: gg/mm/aaaa ore hh:mm"."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicampania-dipartimenti'
ENTE = 'Università della Campania Luigi Vanvitelli'
FONTE = 'Dipartimenti Vanvitelli'
BASE = 'https://www.pubblicazioni.unicampania.it'
# struttura_id del portale → dipartimento (letti dagli iframe dei siti di dipartimento)
STRUTTURE = {
    500003: 'Dipartimento di Scienze Mediche e Chirurgiche Avanzate',
    500004: 'Dipartimento di Medicina di Precisione',
    500005: 'Dipartimento di Ingegneria',
    500006: 'Dipartimento di Salute Mentale e Fisica e Medicina Preventiva',
    500007: 'Dipartimento di Scienze e Tecnologie Ambientali, Biologiche e Farmaceutiche',
    500008: 'Dipartimento di Architettura e Disegno Industriale',
    500009: 'Dipartimento di Giurisprudenza',
    500010: 'Dipartimento di Matematica e Fisica',
    500011: 'Dipartimento di Lettere e Beni Culturali',
    500013: 'Dipartimento di Scienze Politiche',
    500014: 'Dipartimento Multidisciplinare di Specialità Medico-Chirurgiche e Odontoiatriche',
    500015: 'Dipartimento di Economia',
    500017: 'Dipartimento di Psicologia',
    90061: 'Dipartimento di Medicina Sperimentale',
}
# avvisi riservati al personale interno o atti che non sono selezioni
FUORI = re.compile(r'personale (tecnico[- ]amministrativo )?(interno|dipendente)|ricognizione interna|avviso interno|manifestazione di interesse per (la fornitura|il servizio)|indagine di mercato|\belezion', re.I)


def raccogli(oggi):
    out, letti, visti = [], 0, set()
    for sid, dip in STRUTTURE.items():
        time.sleep(1)
        url = f'{BASE}/trasparenza/bandi?struttura_id={sid}'
        p = Fetcher.get(url, impersonate='chrome', timeout=60)
        if p.status != 200:
            continue
        h = p.html_content
        letti += 1
        for blocco in h.split('<b>Oggetto: </b>')[1:]:
            oggetto = testo(blocco.split('<br')[0].split('</li>')[0])
            sc = re.search(r'<b>Scadenza: </b>\s*([0-9/.-]+)(?:\s*ore\s*(\d{1,2}[:.]\d{2}))?', blocco)
            scadenza = data(sc[1]) if sc else None
            pdf = re.search(r'href="(/data/[^"]+\.pdf)"', blocco, re.I)
            if not scadenza or scadenza < oggi or not oggetto or not pdf:
                continue
            if SCARTA.search(oggetto) or FUORI.search(oggetto):
                continue
            pub = re.search(r'<b>Data di pubblicazione: </b>\s*([0-9-]+)', blocco)
            # id: sigla della struttura e numero di pratica nel nome dei PDF ("DMF_18849_..."), altrimenti il nome del primo PDF
            num = re.search(r'/([A-Za-z]+_\d+)_', pdf[1])
            chiave = num[1] if num else pdf[1].rsplit('/', 1)[1][:-4][:60]
            idd = f'albo-{SLUG}-{sid}-{chiave}'
            if idd in visti:
                continue
            visti.add(idd)
            out.append({
                'id': idd, 'fonte': FONTE, 'ente': ENTE, 'titolo': oggetto[:300], 'scadenza': scadenza,
                'ora': sc[2].replace('.', ':') if sc and sc[2] else None,
                'url': BASE + pdf[1].replace(' ', '%20'), 'urlFonte': url,
                'pubblicato': data(pub[1]) if pub else '', 'dipartimento': dip,
            })
    if letti < len(STRUTTURE) // 2:
        raise RuntimeError(f'{FONTE}: letti solo {letti} elenchi di struttura su {len(STRUTTURE)}, portale cambiato?')
    return out
