"""Albo Univpm: pagine "Bandi in scadenza" e "Concorsi" di www.univpm.it (elenchi .RAElencoCanali con "Scadenza: 11 gennaio 2027" nella sintesi).
L'albo ufficiale online non ha l'elenco nell'HTML; i concorsi docenti/PTA passano anche da PICA."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'univpm'
ENTE = 'Università Politecnica delle Marche'
BASE = 'https://www.univpm.it/Entra/'
PAGINE = {
    'Didattica/Bandi_in_scadenza/Borse_di_studio': 'Borse di studio per attività di ricerca',
    'Didattica/Bandi_in_scadenza/Collaborazioni_part_time': 'Collaborazioni part time studenti',
    'Didattica/Bandi_in_scadenza/Premi_di_laurea_1': 'Premi di laurea',
    'Didattica/Bandi_in_scadenza/Attivita_studentesche': 'Attività studentesche',
    'Didattica/Bandi_in_scadenza/Master': 'Master universitari',
    'Didattica/Bandi_in_scadenza/Corsi_di_perfezionamento_bandi': 'Corsi di perfezionamento',
    'Ateneo/Bandi_concorsi_e_gare/Concorsi/Personale_docente': 'Personale docente',
    'Ateneo/Bandi_concorsi_e_gare/Concorsi/Pre-ruolo_universitario': 'Pre-ruolo universitario',
    'Ateneo/Bandi_concorsi_e_gare/Concorsi/Personale_Tecnico_Amministrativo_2': 'Personale tecnico-amministrativo',
    'Ateneo/Bandi_concorsi_e_gare/Concorsi/Concorsi_Vari': 'Concorsi vari',
    'Albo_Ufficiale_on_line/Collaborazioni_ed_incarichi_esterni': 'Collaborazioni ed incarichi esterni',
}


def raccogli(oggi):
    out, totale = [], 0
    for pagina, cat in PAGINE.items():
        time.sleep(0.5)  # cortesia verso il server
        p = Fetcher.get(BASE + pagina, impersonate='chrome', timeout=40)
        if p.status != 200:
            raise RuntimeError(f'Univpm: HTTP {p.status} su {pagina}')
        for v in p.css('.RAElencoCanali'):
            a = v.css('h2 a')
            if not a:
                continue
            totale += 1
            sintesi = testo(v.css('.Sintesi')[0].get_all_text()) if v.css('.Sintesi') else ''
            m = re.search(r'scadenz\w*\s*:?\s*(.{0,40})', sintesi, re.I)
            scadenza = data(m[1]) if m else None
            nome = testo(a[0].get_all_text())
            # il titolo del link è spesso generico ("Borse di studio"): il bando vero sta nella prima riga della sintesi
            prima = re.split(r'\s*(responsabile|scadenza)\b', sintesi, flags=re.I)[0].strip()
            titolo = f'{nome}: {prima}' if prima and len(nome) < 60 else nome
            if not scadenza or scadenza < oggi or SCARTA.search(nome):
                continue
            href = a[0].attrib['href']
            out.append({
                'id': 'albo-univpm-' + re.sub(r'[^A-Za-z0-9_/-]', '', href.split('/Entra/')[-1])[-150:],
                'fonte': 'Albo Univpm', 'ente': ENTE, 'titolo': titolo[:300], 'scadenza': scadenza,
                'url': href if href.startswith('http') else BASE + href.lstrip('/'), 'urlFonte': BASE + pagina,
                'extra': f'{cat} · {sintesi[:250]}',
            })
    if not totale:
        raise RuntimeError('Univpm: nessun bando letto, struttura cambiata?')
    visti = set()
    return [r for r in out if not (r['id'] in visti or visti.add(r['id']))]
