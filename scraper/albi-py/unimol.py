"""Albo Molise: titulus-unimol.cineca.it/albo/ (albo Titulus di Cineca, letto con titulus() di _titulus7.py).
Il robots.txt di www.unimol.it chiude tutto: si legge solo l'albo su Cineca, che non ha robots.txt."""
from _titulus7 import titulus
from _titulus6 import CODA

SLUG = 'unimol'
ENTE = 'Università del Molise'


def raccogli(oggi):
    return [b for b in titulus('titulus-unimol.cineca.it', SLUG, ENTE, 'Albo Molise', oggi) if not CODA.search(b['titolo'])]
