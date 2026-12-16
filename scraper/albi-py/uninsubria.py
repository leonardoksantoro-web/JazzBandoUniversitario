"""Albo Insubria: titulus-uninsubria.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'uninsubria'
ENTE = "Università dell'Insubria"


def raccogli(oggi):
    return titulus('https://titulus-uninsubria.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo Insubria', oggi, mio=r'insubria')
