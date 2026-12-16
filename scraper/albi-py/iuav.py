"""Albo IUAV: titulus-iuav.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'iuav'
ENTE = "Università IUAV di Venezia"


def raccogli(oggi):
    return titulus('https://titulus-iuav.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo IUAV', oggi, mio=r'iuav')
