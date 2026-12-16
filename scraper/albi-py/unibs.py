"""Albo UniBS: titulus-unibrescia.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'unibs'
ENTE = "Università di Brescia"


def raccogli(oggi):
    return titulus('https://titulus-unibrescia.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniBS', oggi, mio=r'brescia')
