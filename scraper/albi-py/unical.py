"""Albo Unical: titulus-unical.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in _titulus7.py).
Il portale www.unical.it non ha un elenco bandi e la trasparenza (portaleamministrazionetrasparente.it) ha un controllo anti-bot."""
import re
from _titulus7 import titulus
from _comune import SCARTA

SLUG = 'unical'
ENTE = 'Università della Calabria'
# "Pubblicazione Decreti Direttoriali DIAM repertorio numero 0000226/2026 del 15/12/2026 - <oggetto vero>"
PREFISSO = re.compile(r'^Pubblicazione (?:Decreti \w+ \S+ repertorio numero|prot num\.) \S+ del \S+ - ', re.I)


def raccogli(oggi):
    out = []
    for b in titulus('titulus-unical.cineca.it', SLUG, ENTE, 'Albo Unical', oggi):
        b['titolo'] = PREFISSO.sub('', b['titolo'])
        if not SCARTA.search(b['titolo']):
            out.append(b)
    return out
