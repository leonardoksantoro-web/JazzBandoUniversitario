"""Dipartimenti UniGe: l'albo online di ateneo (unige.it/albo/, tabella a 6 colonne come Titulus) pubblica anche i bandi dei dipartimenti
(borse di ricerca, incarichi di lavoro autonomo e di collaborazione scientifica, insegnamenti nelle scuole di specializzazione),
che l'albo UniGe (albi/unige.js, piattaforma incarichi.unige.it) non legge. Qui si tengono solo le righe richieste da un dipartimento,
una scuola o un centro; gli atti degli uffici centrali arrivano già da MUR e PICA. Parser e scadenza come _titulus6.py."""
import re
from _titulus6 import titulus6

SLUG = 'unige-dipartimenti'
ENTE = 'Università di Genova'
FONTE = 'Dipartimenti UniGe'
STRUTTURA = re.compile(r'(Dipartimento|Scuola|Centro)\b.*$', re.I)
# determine di conferimento a una persona già scelta ("DIEC - Dott. Rossi Mario - Determina ... conferimento incarico"): non sono bandi
ASSEGNATO = re.compile(r'^\w+\s*-\s*(Dott|Prof|Sig)\.?(ssa)?\b|determina n\.\s*\d+.{0,40}conferimento incarico|^[^-]{3,40} - incarico di docenza', re.I)


def raccogli(oggi):
    out = []
    for b in titulus6('https://unige.it/albo/', SLUG, ENTE, FONTE, oggi):
        m = STRUTTURA.search(b['extra'])
        if not m or ASSEGNATO.search(b['titolo']):
            continue
        b['dipartimento'] = m[0] if m[1].lower() == 'dipartimento' else None
        out.append(b)
    return out
