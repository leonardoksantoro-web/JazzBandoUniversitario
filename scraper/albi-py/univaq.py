"""Albo L'Aquila: protocollo.univaq.it/albo/ (albo Titulus di Cineca, ma a 6 colonne: senza la tipologia, quindi titulus() di _titulus7.py
non lo legge). Parser in _titulus6.py.
Stesse regole di titulus(): scadenza nell'oggetto, altrimenti fine pubblicazione se l'affissione dura al massimo 45 giorni."""
from _titulus6 import titulus6

SLUG = 'univaq'
ENTE = "Università dell'Aquila"

def raccogli(oggi):
    return titulus6('https://protocollo.univaq.it/albo/', SLUG, ENTE, "Albo L'Aquila", oggi, "Università degli Studi - L'Aquila - ")
