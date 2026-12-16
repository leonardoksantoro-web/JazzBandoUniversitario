"""Albo UniUPO: titulus-unipmn.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'uniupo'
ENTE = "Università del Piemonte Orientale"


def raccogli(oggi):
    return titulus('https://titulus-unipmn.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniUPO', oggi, mio=r'piemonte|upo')
