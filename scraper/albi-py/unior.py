"""Albo L'Orientale: titulus-unior.cineca.it/albo/ (albo Titulus di Cineca, letto con titulus() di _titulus7.py)."""
from _titulus7 import titulus
from _titulus6 import CODA

SLUG = 'unior'
ENTE = "Università di Napoli L'Orientale"


def raccogli(oggi):
    return [b for b in titulus('titulus-unior.cineca.it', SLUG, ENTE, "Albo L'Orientale", oggi) if not CODA.search(b['titolo'])]
