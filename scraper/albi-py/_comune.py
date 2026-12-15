"""Aiuti condivisi dagli albi Python (il file inizia con _ quindi run.py non lo esegue come albo)."""
import re, html

MESI = {m: i for i, m in enumerate(['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'], 1)}


def data(s):
    """'15/12/2026', '15-12-2026', '15.12.2026', '15 dicembre 2026', '2026-12-15' -> '2026-12-15' (o None)."""
    s = str(s or '')
    m = re.search(r'\b(20\d{2})-(\d{2})-(\d{2})\b', s)
    if m:
        return f'{m[1]}-{m[2]}-{m[3]}'
    m = re.search(r'\b(0?[1-9]|[12]\d|3[01])[/.-](0?[1-9]|1[0-2])[/.-](20\d{2})\b', s)
    if m:
        return f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}'
    m = re.search(r'\b(0?[1-9]|[12]\d|3[01])\s+(' + '|'.join(MESI) + r')\s+(20\d{2})\b', s, re.I)
    if m:
        return f'{m[3]}-{MESI[m[2].lower()]:02d}-{int(m[1]):02d}'
    return None


def testo(s):
    """Toglie i tag, decodifica le entità, comprime gli spazi."""
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', ' ', str(s or '')))).strip()


# Atti che seguono un bando e non sono bandi: commissioni, esiti, graduatorie...
SCARTA = re.compile(r'^(esito|esiti|nomina|criteri|elenco|approvazione|rettifica|calendario|convocazione|diario|graduatori|verbal|annullament|revoca|decreto di (nomina|approvazione))|nomina (della )?commission|esito della selezione|ammessi (al|alla)', re.I)
