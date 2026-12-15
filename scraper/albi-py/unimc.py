"""Albo Unimc: titulus-unimc.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in unife.py)."""
from unife import titulus

SLUG = 'unimc'
ENTE = "Università di Macerata"


def raccogli(oggi):
    return titulus('titulus-unimc.cineca.it', SLUG, ENTE, 'Albo Unimc', oggi)
