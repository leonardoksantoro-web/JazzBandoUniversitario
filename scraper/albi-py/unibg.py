"""Albo UniBg: protocollo.unibg.it/albo/viewer (Titulus Cineca, una tabella HTML con tutti gli atti in pubblicazione).

Parser in _titulus_viewer.py.
"""
from _titulus_viewer import titulus

SLUG = 'unibg'
ENTE = 'Università di Bergamo'

def raccogli(oggi):
    return titulus('https://protocollo.unibg.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniBg', oggi, mio=r'bergamo')
