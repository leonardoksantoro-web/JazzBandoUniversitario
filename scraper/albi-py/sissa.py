"""Albo SISSA: titulus-sissa.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in unibg.titulus()."""
from unibg import titulus

SLUG = 'sissa'
ENTE = "SISSA Trieste"


def raccogli(oggi):
    return titulus('https://titulus-sissa.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo SISSA', oggi, mio=r'sissa')
