"""Albo Salerno: protocollo.unisa.it/albo/ (albo Titulus di Cineca, letto con titulus() di _titulus7.py)."""
from _titulus7 import titulus
from _titulus6 import CODA

SLUG = 'unisa'
ENTE = 'Università di Salerno'


def raccogli(oggi):
    return [b for b in titulus('protocollo.unisa.it', SLUG, ENTE, 'Albo Salerno', oggi) if not CODA.search(b['titolo'])]
