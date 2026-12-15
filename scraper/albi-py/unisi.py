"""Albo Unisi: titulus-unisi.cineca.it/albo/ (albo Titulus di Cineca; il parser sta in unife.py)."""
from unife import titulus

SLUG = 'unisi'
ENTE = "Università di Siena"


def raccogli(oggi):
    return titulus('titulus-unisi.cineca.it', SLUG, ENTE, 'Albo Unisi', oggi)
