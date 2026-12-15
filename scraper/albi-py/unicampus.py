"""Albo Campus Bio-Medico: unicampus.it/ateneo/concorsi/<categoria>/ (elenco con data di pubblicazione "Mar 15 Dic, 2026", dal più recente);
la scadenza ("Scadenza presentazione domande") sta nella scheda /concorso/<slug>/."""
import re, time, datetime
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unicampus'
ENTE = 'Università Campus Bio-Medico di Roma'
BASE = 'https://www.unicampus.it/ateneo/concorsi/'
CATEGORIE = {
    'ricercatori': 'Ricercatori RTT', 'docenti-a-contratto': 'Docenti a contratto', 'assegnisti': 'Assegni di ricerca',
    'contratti-di-ricerca': 'Contratti di ricerca', 'incarichi-di-ricerca': 'Incarichi di ricerca', 'incarichi-post-doc': 'Incarichi post-doc',
    'tecnologi': 'Tecnologi', 'borse-di-studio-post-lauream-per-attivita-di-ricerca': 'Borse di studio post-lauream per attività di ricerca',
    'ulteriori-bandi': 'Ulteriori bandi', 'professori-i-e-ii-procedure-selettive': 'Professori I e II fascia',
}
MESI = {m: i for i, m in enumerate(['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'], 1)}


def _pub(s):
    m = re.search(r'(\d{1,2}) (\w{3})\w*, (20\d\d)', s)
    return f'{m[3]}-{MESI[m[2].lower()]:02d}-{int(m[1]):02d}' if m and m[2].lower() in MESI else None


# categorie a tipo univoco (le altre: decide il classificatore a parole chiave)
TIPO = {'ricercatori': 'Ricercatore (RTT/RTD)', 'assegnisti': 'Assegno di ricerca', 'contratti-di-ricerca': 'Contratto di ricerca', 'incarichi-di-ricerca': 'Incarico di ricerca',
        'incarichi-post-doc': 'Post-doc', 'tecnologi': 'Tecnologo', 'professori-i-e-ii-procedure-selettive': 'Professore'}


def raccogli(oggi):
    soglia = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=75)).isoformat()
    voci, letti = {}, 0
    for cat, nome in CATEGORIE.items():
        h = Fetcher.get(BASE + cat + '/', impersonate='chrome', timeout=30).html_content
        for a in re.finditer(r'<a [^>]*href="(https://www\.unicampus\.it/concorso/[^"]+)"[^>]*>(.*?)</a>', h, re.S):
            letti += 1
            pub = _pub(testo(a[2]))
            tit = re.search(r'<span[^>]*>(.*?)</span>', a[2], re.S)
            if tit and pub and pub >= soglia:
                voci.setdefault(a[1], (testo(tit[1]), pub, nome, cat))
        time.sleep(0.4)
    if not letti:
        raise RuntimeError('Albo Campus Bio-Medico: nessun concorso letto, struttura cambiata?')
    out = []
    for url, (titolo, pub, nome, cat) in list(voci.items())[:40]:
        if SCARTA.search(titolo):
            continue
        time.sleep(0.4)
        t = testo(Fetcher.get(url, impersonate='chrome', timeout=30).html_content)
        m = re.search(r'Scadenza presentazione domande (.{0,40})', t)
        scadenza = data(m[1]) if m else None
        if not scadenza or scadenza < oggi:
            continue
        desc = re.search(re.escape(titolo) + r' (.{0,300})', t)
        out.append({
            'id': f'albo-{SLUG}-{url.rstrip("/").rsplit("/", 1)[1][:80]}', 'fonte': 'Albo Campus Bio-Medico', 'ente': ENTE,
            'titolo': titolo, 'scadenza': scadenza, 'pubblicato': pub, 'url': url, 'urlFonte': BASE + cat + '/',
            'extra': nome + (' · ' + desc[1] if desc else ''), 'tipoCerto': TIPO.get(cat),
        })
    return out
