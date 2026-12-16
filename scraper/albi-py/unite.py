"""Albo Teramo: titulus-unite.cineca.it/albo/ (albo Titulus a 6 colonne, letto con titulus6() di _titulus6.py)."""
from _titulus6 import titulus6

SLUG = 'unite'
ENTE = 'Università di Teramo'


def raccogli(oggi):
    return titulus6('https://titulus-unite.cineca.it/albo/', SLUG, ENTE, 'Albo Teramo', oggi, 'Università degli Studi di Teramo-')
