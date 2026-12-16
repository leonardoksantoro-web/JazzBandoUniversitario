"""Albo Unimc: titulus-unimc.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in _titulus7.py)."""
from _titulus7 import titulus

SLUG = 'unimc'
ENTE = "Università di Macerata"


def raccogli(oggi):
    return titulus('titulus-unimc.cineca.it', SLUG, ENTE, 'Albo Unimc', oggi)
