"""Dipartimenti Unito: i siti dei dipartimenti di Torino girano tutti su CampusNet e ognuno ha la sua bacheca "Bandi"
(/do/bandi.pl), che l'albo di ateneo (pubblicazioni.unito.it, albi/unito.js) non riporta per intero: borse di studio di ricerca,
incarichi di lavoro autonomo, bandi esterni, supporto alla didattica. CampusNet esporta la ricerca in XML: una richiesta
per dipartimento, solo i bandi con scadenza da oggi in poi (filtro "Bandi aperti" del sito).
Si scartano gli avvisi interni (riservati al personale d'ateneo), le ammissioni ai master e gli elenchi di operatori economici."""
import re, time, html
from scrapling.fetchers import Fetcher
from _comune import data, testo, SCARTA
from _pdf import testo_pdf

SLUG = 'unito-dipartimenti'
ENTE = 'Università di Torino'
FONTE = 'Dipartimenti Unito'
# host CampusNet → nome del dipartimento (le Scuole sono passate a Drupal e non hanno più /do/bandi.pl)
DIPARTIMENTI = {
    'www.dbmss.unito.it': 'Dipartimento di Biotecnologie Molecolari e Scienze per la Salute',
    'www.dcps.unito.it': 'Dipartimento di Culture, Politica e Società',
    'www.dfe.unito.it': "Dipartimento di Filosofia e Scienze dell'Educazione",
    'www.dg.unito.it': 'Dipartimento di Giurisprudenza',
    'www.dipartimentolingue.unito.it': 'Dipartimento di Lingue e Letterature Straniere e Culture Moderne',
    'www.dipstudistorici.unito.it': 'Dipartimento di Studi Storici',
    'www.disafa.unito.it': 'Dipartimento di Scienze Agrarie, Forestali e Alimentari',
    'www.dsc.unito.it': 'Dipartimento di Scienze Chirurgiche',
    'www.dscb.unito.it': 'Dipartimento di Scienze Cliniche e Biologiche',
    'www.dsm.unito.it': 'Dipartimento di Scienze Mediche',
    'www.dsspp.unito.it': 'Dipartimento di Scienze della Sanità Pubblica e Pediatriche',
    'www.esomas.unito.it': 'Dipartimento di Scienze Economico-Sociali e Matematico-Statistiche',
    'www.est.unito.it': 'Dipartimento di Economia e Statistica',
    'www.management.unito.it': 'Dipartimento di Management',
    'www.neuroscienze.unito.it': 'Dipartimento di Neuroscienze',
    'www.oncology.unito.it': 'Dipartimento di Oncologia',
    'www.studium.unito.it': 'Dipartimento di Studi Umanistici',
    'www.veterinaria.unito.it': 'Dipartimento di Scienze Veterinarie',
    'www.chimica.unito.it': 'Dipartimento di Chimica',
    'www.dbios.unito.it': 'Dipartimento di Scienze della Vita e Biologia dei Sistemi',
    'www.df.unito.it': 'Dipartimento di Fisica',
    'www.dipmatematica.unito.it': 'Dipartimento di Matematica',
    'www.dippsicologia.unito.it': 'Dipartimento di Psicologia',
    'www.dst.unito.it': 'Dipartimento di Scienze della Terra',
    'www.dstf.unito.it': 'Dipartimento di Scienza e Tecnologia del Farmaco',
    'informatica.unito.it': 'Dipartimento di Informatica',
}
# tipologie o oggetti che non sono selezioni aperte a esterni
FUORI = re.compile(r'\binterni\b|\binterno\b|selezione interna|_INT_|/INT_|ammissione ai master|^master$|operator.{0,12}economic|finanziamento progetti|internazionalit|travel grant', re.I)


def campo(rec, nome):
    m = re.search(rf'<{nome}>(.*?)</{nome}>', rec, re.S)
    return html.unescape(m[1]).strip() if m else ''


# intestazione del bando nel PDF: dalla prima riga "SELEZIONE..."/"AVVISO..." fino ai "Visto" del decreto
INTESTA = re.compile(r'((?:SELEZIONE|BANDO DI|AVVISO|PROCEDURA|CONFERIMENTO|PUBBLICA SELEZIONE)[\s\S]{20,700}?)\n\s*(?:Vist[oia]|IL DIRETTORE|LA DIRETTRICE|Premess|Considerat|Richiamat)')


def oggetto_pdf(host, idr):
    """Oggetto letto dal PDF del bando, per le schede che come oggetto hanno solo un codice ("CPS/RIC/EST 42/2026")."""
    p = Fetcher.get(f'https://{host}/do/bandi.pl/Show?_id={idr}', impersonate='chrome', timeout=40)
    f = re.search(r'href="(/do/bandi\.pl/ShowFile\?_id=[^"]+field=documenti[^"&]+)"', p.html_content)
    if not f:
        return ''
    time.sleep(1)
    m = INTESTA.search(testo_pdf(f'https://{host}' + html.unescape(f[1]), pagine=1))
    return testo(m[1])[:300] if m else ''


def raccogli(oggi):
    filtro = f'%7bscadenza%7d%20ge%20%22{oggi.replace("-", "%2f")}%22'
    out, letti, pdf_letti = [], 0, 0
    for host, dip in DIPARTIMENTI.items():
        time.sleep(1)
        url = f'https://{host}/do/bandi.pl/Search?search={filtro};format=XML;max=500'
        try:
            p = Fetcher.get(url, impersonate='chrome', timeout=40)
        except Exception:
            continue  # un sito di dipartimento giù non ferma gli altri
        x = p.body.decode('utf-8', 'replace') if isinstance(p.body, bytes) else str(p.body)
        if p.status != 200 or '<records>' not in x:
            continue
        letti += 1
        for rec in re.findall(r'<rec _id="[^"]+">.*?</rec>', x, re.S):
            idr, oggetto, tipologia = campo(rec, '_id'), testo(campo(rec, 'oggetto')), testo(campo(rec, 'tipologia'))
            sc = campo(rec, 'scadenza')
            scadenza = data(sc.replace('/', '-')[:10])
            descr = testo(campo(rec, 'descrizione'))
            if not scadenza or scadenza < oggi or campo(rec, 'concluso') == '1' or not oggetto:
                continue
            if FUORI.search(tipologia) or FUORI.search(oggetto) or SCARTA.search(oggetto):
                continue
            # oggetti come "Bando POLOCLE_CPS/EST_32/2026" non dicono niente: si aggiunge la descrizione o, se manca, l'intestazione del PDF
            titolo = oggetto
            if len(oggetto) < 50 and descr:
                titolo = f'{oggetto} – {descr[:200]}'
            elif len(oggetto) < 50 and pdf_letti < 30:
                pdf_letti += 1
                time.sleep(1)
                try:
                    titolo = ' – '.join(x for x in (oggetto, oggetto_pdf(host, idr)) if x)
                except Exception:
                    pass
            ora = re.search(r'\b(\d{1,2}:\d{2})$', sc)
            out.append({
                'id': f'albo-{SLUG}-{host.split(".")[-3]}-{idr}', 'fonte': FONTE, 'ente': ENTE,
                'titolo': titolo[:300], 'scadenza': scadenza, 'ora': ora[1] if ora else None,
                'url': f'https://{host}/do/bandi.pl/Show?_id={idr}', 'urlFonte': f'https://{host}/do/bandi.pl/Home',
                'pubblicato': data(campo(rec, 'pubblicazione').replace('/', '-')[:10]) or '',
                'dipartimento': dip, 'descrizione': descr[:700] or None, 'extra': tipologia,
            })
    if letti < len(DIPARTIMENTI) // 2:
        raise RuntimeError(f'{FONTE}: letti solo {letti} siti di dipartimento su {len(DIPARTIMENTI)}, CampusNet cambiato?')
    return out
