"""Albo Poliba: titulus-poliba.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in _titulus7.py).
Il sito www.poliba.it non ha elenchi di bandi con scadenza (pagine statiche e PICA)."""
from _titulus7 import titulus

SLUG = 'poliba'
ENTE = 'Politecnico di Bari'


def raccogli(oggi):
    return titulus('titulus-poliba.cineca.it', SLUG, ENTE, 'Albo Poliba', oggi)
