"""Albo UniUD: titulus-uniud.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in unibg.titulus()."""
from unibg import titulus

SLUG = 'uniud'
ENTE = "Università di Udine"


def raccogli(oggi):
    return titulus('https://titulus-uniud.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniUD', oggi, mio=r'udine')
