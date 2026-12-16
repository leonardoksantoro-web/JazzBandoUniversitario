"""Albo Tuscia: titulus-unitus.cineca.it/albo/ (albo Titulus a 6 colonne, letto con titulus6() di _titulus6.py).
Il sito unitus.it sparpaglia i bandi in pagine per dipartimento e cartelle di PDF senza date: l'albo è l'unica fonte con le date."""
from _titulus6 import titulus6

SLUG = 'unitus'
ENTE = 'Università della Tuscia'


def raccogli(oggi):
    return titulus6('https://titulus-unitus.cineca.it/albo/', SLUG, ENTE, 'Albo Tuscia', oggi)
