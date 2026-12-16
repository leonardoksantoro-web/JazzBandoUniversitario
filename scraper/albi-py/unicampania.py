"""Albo Vanvitelli: titulus.cressi.unicampania.it/albo/ (albo Titulus di Cineca, letto con titulus() di _titulus7.py)."""
from _titulus7 import titulus
from _titulus6 import CODA

SLUG = 'unicampania'
ENTE = 'Università della Campania Luigi Vanvitelli'


def raccogli(oggi):
    return [b for b in titulus('titulus.cressi.unicampania.it', SLUG, ENTE, 'Albo Vanvitelli', oggi) if not CODA.search(b['titolo'])]
