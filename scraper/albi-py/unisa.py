"""Albo Salerno: protocollo.unisa.it/albo/ (albo Titulus di Cineca, letto con titulus() di unife.py)."""
from unife import titulus
from univaq import CODA

SLUG = 'unisa'
ENTE = 'Università di Salerno'


def raccogli(oggi):
    return [b for b in titulus('protocollo.unisa.it', SLUG, ENTE, 'Albo Salerno', oggi) if not CODA.search(b['titolo'])]
