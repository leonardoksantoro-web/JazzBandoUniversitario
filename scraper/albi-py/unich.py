"""Albo Chieti-Pescara: elenchi "in espletamento" di unich.it/ateneo/bandi-gare-e-concorsi (Drupal), con data di pubblicazione e di scadenza.
L'albo ufficiale (unich.albotelematicoisweb.it) sta dietro una verifica anti-bot: non si usa."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'unich'
ENTE = 'Università di Chieti-Pescara'
B = 'https://www.unich.it/ateneo/'
PAGINE = {
    'concorsi-e-gare/borse-e-incarichi/espletamento': 'Borse e incarichi',
    'concorsi-e-gare/assegni-di-ricerca/espletamento': 'Assegni di ricerca',
    'bandi-gare-e-concorsi/personale-docente-e-ricercatore/contratti-di-ricerca/espletamento': 'Contratti di ricerca',
    'bandi-gare-e-concorsi/personale-docente-e-ricercatore/incarichi-di-ricerca': 'Incarichi di ricerca',
    'bandi-gare-e-concorsi/personale-docente-e-ricercatore/incarichi-post-doc': 'Incarichi post-doc',
    'bandi-gare-e-concorsi/personale-docente-e-ricercatore/incarichi-insegnamento-vacanti': 'Incarichi di insegnamento vacanti (docenza a contratto)',
    'bandi-gare-e-concorsi/personale-tecnico-amministrativo/bandi-pta/bandi-pta/espletamento': 'Personale tecnico-amministrativo',
    'bandi-gare-e-concorsi/personale-tecnico-amministrativo/tecnologi/tecnologi/espletamento': 'Tecnologi',
    'bandi-gare-e-concorsi/studenti/tutorato-percorsi-di-eccellenza-premi-di-laurea/espletamento': 'Studenti: tutorato, percorsi di eccellenza, premi di laurea',
}


def raccogli(oggi):
    out, ok, visti = [], 0, set()
    for pag, cat in PAGINE.items():
        p = Fetcher.get(B + pag, impersonate='chrome', timeout=30)
        time.sleep(0.4)
        if p.status != 200:  # una sezione spostata non deve fermare le altre; se mancano tutte, errore sotto
            continue
        ok += 1
        for li in re.split(r'<li class="mb-5">', p.html_content)[1:]:
            a = re.search(r'<h2 class="card-title"><a href="([^"]+)"[^>]*>(.*?)</a>', li, re.S)
            sc = re.search(r'Data di scadenza</h3>\s*<p[^>]*><time[^>]*>([^<]+)', li)
            if not a or not sc:
                continue
            titolo, scadenza = testo(a[2]), data(sc[1])
            if not scadenza or scadenza < oggi or SCARTA.search(titolo) or a[1] in visti:
                continue
            visti.add(a[1])
            pub = re.search(r'Data di pubblicazione</h3>\s*<p[^>]*><time[^>]*>([^<]+)', li)
            sotto = testo(re.sub(r'<h2.*?</h2>', '', li.split('Data di pubblicazione')[0], flags=re.S))
            dip = re.search(r'(Dipartimento d[a-z\']* [^,;]+?)(?= CUP| Cds| CdS| Corso| Codice| Resp|$)', sotto)
            out.append({
                'id': f'albo-{SLUG}-{a[1].rstrip("/").rsplit("/", 1)[1][:80]}', 'fonte': 'Albo Chieti-Pescara', 'ente': ENTE,
                'titolo': titolo, 'scadenza': scadenza, 'pubblicato': data(pub[1]) if pub else None,
                'url': 'https://www.unich.it' + a[1] if a[1].startswith('/') else a[1], 'urlFonte': B + pag,
                'dipartimento': dip[1].strip() if dip else None, 'extra': f'{sotto[:200]} ({cat})',
            })
    if not ok:
        raise RuntimeError('Albo Chieti-Pescara: nessuna sezione raggiungibile, struttura cambiata?')
    return out
