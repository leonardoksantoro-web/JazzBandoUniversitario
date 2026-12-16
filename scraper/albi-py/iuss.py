"""Albo IUSS: titulus-iusspavia.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'iuss'
ENTE = "Scuola Universitaria Superiore IUSS Pavia"


def raccogli(oggi):
    return titulus('https://titulus-iusspavia.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo IUSS', oggi, mio=r'iuss')
