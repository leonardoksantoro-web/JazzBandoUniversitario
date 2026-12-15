"""Albo L'Orientale: titulus-unior.cineca.it/albo/ (albo Titulus di Cineca, letto con titulus() di unife.py)."""
from unife import titulus
from univaq import CODA

SLUG = 'unior'
ENTE = "Università di Napoli L'Orientale"


def raccogli(oggi):
    return [b for b in titulus('titulus-unior.cineca.it', SLUG, ENTE, "Albo L'Orientale", oggi) if not CODA.search(b['titolo'])]
