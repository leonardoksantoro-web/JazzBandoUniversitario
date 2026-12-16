"""Albo Unistrapg: titulus-unistrapg.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in _titulus7.py)."""
from _titulus7 import titulus

SLUG = 'unistrapg'
ENTE = "Università per Stranieri di Perugia"


def raccogli(oggi):
    return titulus('titulus-unistrapg.cineca.it', SLUG, ENTE, 'Albo Unistrapg', oggi)
