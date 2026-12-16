"""Albo Unipg: titulus-unipg.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in _titulus7.py)."""
from _titulus7 import titulus

SLUG = 'unipg'
ENTE = "Università di Perugia"


def raccogli(oggi):
    return titulus('titulus-unipg.cineca.it', SLUG, ENTE, 'Albo Unipg', oggi)
