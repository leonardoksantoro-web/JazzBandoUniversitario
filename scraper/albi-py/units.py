"""Albo UniTS: titulus-units.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'units'
ENTE = "Università di Trieste"


def raccogli(oggi):
    return titulus('https://titulus-units.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniTS', oggi, mio=r'trieste')
