"""Albo UniPV: alboufficiale.unipv.it (Titulus Cineca), scadenza = quella nell'oggetto o fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'unipv'
ENTE = 'Università di Pavia'


def raccogli(oggi):
    return titulus('https://alboufficiale.unipv.it/', SLUG, ENTE, 'Albo UniPV', oggi, mio=r'pavia')
