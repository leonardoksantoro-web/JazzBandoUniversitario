"""Albo Ca' Foscari: titulus-cafoscari.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in _titulus_viewer.titulus()."""
from _titulus_viewer import titulus

SLUG = 'unive'
ENTE = "Università Ca' Foscari Venezia"


def raccogli(oggi):
    return titulus('https://titulus-cafoscari.cineca.it/albo/viewer?view=html', SLUG, ENTE, "Albo Ca' Foscari", oggi, mio=r'foscari')
