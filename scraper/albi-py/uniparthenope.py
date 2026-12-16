"""Albo Parthenope: titulus-uniparthenope.cineca.it/albo/ (albo Titulus di Cineca, letto con titulus() di _titulus7.py).
Il sito www.uniparthenope.it ha la catena SSL incompleta: l'albo su Cineca no."""
from _titulus7 import titulus
from _titulus6 import CODA

SLUG = 'uniparthenope'
ENTE = 'Università di Napoli Parthenope'


def raccogli(oggi):
    return [b for b in titulus('titulus-uniparthenope.cineca.it', SLUG, ENTE, 'Albo Parthenope', oggi) if not CODA.search(b['titolo'])]
