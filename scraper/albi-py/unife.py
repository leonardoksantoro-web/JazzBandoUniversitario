"""Albo Unife: titulus-uniferrara.cineca.it/albo/ (albo ufficiale Titulus di Cineca, una tabella con tutto ciò che è in pubblicazione).
Colonne: numero, data, richiedente (struttura), oggetto (link al PDF), inizio e fine pubblicazione, tipologia / ambito.
Parser in _titulus7.py."""
from _titulus7 import titulus

SLUG = 'unife'
ENTE = 'Università di Ferrara'

def raccogli(oggi):
    return titulus('titulus-uniferrara.cineca.it', SLUG, ENTE, 'Albo Unife', oggi)
