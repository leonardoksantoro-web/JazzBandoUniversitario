"""Albo UniPV: alboufficiale.unipv.it (Titulus Cineca), scadenza = quella nell'oggetto o fine pubblicazione. Motore in unibg.titulus()."""
from unibg import titulus

SLUG = 'unipv'
ENTE = 'Università di Pavia'


def raccogli(oggi):
    return titulus('https://alboufficiale.unipv.it/', SLUG, ENTE, 'Albo UniPV', oggi, mio=r'pavia')
