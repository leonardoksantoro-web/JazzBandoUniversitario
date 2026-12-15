"""Albo Scuola Superiore Meridionale: ssmeridionale.it/bando-di-concorso-pubblico/ carica le tabelle via admin-ajax (action filtra_per_anno),
una per categoria: colonne data, scadenza, oggetto (link alla scheda /avcp/...), stato."""
import re, time
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA

SLUG = 'ssm'
ENTE = 'Scuola Superiore Meridionale'
FONTE = 'https://www.ssmeridionale.it/bando-di-concorso-pubblico/'
# valori di setBandi() nella pagina; "Allievi-Ordinari" e "Dottorati" sono ammissioni, già coperte da MUR/Universitaly
CATEGORIE = {
    'personale-tecnico-amministrativo': 'Personale tecnico-amministrativo', 'incarichi-post-doc': 'Incarichi post-doc',
    'personale-docente': 'Personale docente', 'personale-ricercatore': 'Personale ricercatore (RTT)',
    'contratti-di-ricerca': 'Contratti di ricerca', 'assegnisti-di-ricerca': 'Assegni di ricerca',
}


TIPO = {'personale-tecnico-amministrativo': 'Personale tecnico-amministrativo', 'incarichi-post-doc': 'Post-doc', 'personale-docente': 'Professore',
        'personale-ricercatore': 'Ricercatore (RTT/RTD)', 'contratti-di-ricerca': 'Contratto di ricerca', 'assegnisti-di-ricerca': 'Assegno di ricerca'}


def raccogli(oggi):
    out, letti = [], 0
    for cat, nome in CATEGORIE.items():
        p = Fetcher.post('https://www.ssmeridionale.it/wp-admin/admin-ajax.php', impersonate='chrome', timeout=30, data={
            'action': 'filtra_per_anno', 'anno': 'tutti', 'categBandi': cat, 'limitBandi': '30', 'stato': '0', 'page_url': FONTE + f'?categBandi={cat}'})
        if p.status != 200:
            raise RuntimeError(f'Albo SSM: HTTP {p.status} su {cat}')
        for r in p.css('tr'):
            td = r.css('td')
            a = r.css('a')
            if len(td) < 4 or not a:
                continue
            letti += 1
            titolo, scadenza = testo(td[2].get_all_text()), data(testo(td[1].get_all_text()))
            if not scadenza or scadenza < oggi or SCARTA.search(titolo) or re.search(r'progressione economica', titolo, re.I):
                continue
            url = a[0].attrib['href']
            out.append({
                'id': f'albo-{SLUG}-{url.rstrip("/").rsplit("/", 1)[1][:80]}', 'fonte': 'Albo SSM', 'ente': ENTE, 'titolo': titolo,
                'scadenza': scadenza, 'pubblicato': data(testo(td[0].get_all_text())), 'url': url, 'urlFonte': FONTE + f'?categBandi={cat}',
                'extra': nome, 'tipoCerto': TIPO[cat],
            })
        time.sleep(0.4)
    if not letti:
        raise RuntimeError('Albo SSM: nessun bando letto, struttura cambiata?')
    return out
