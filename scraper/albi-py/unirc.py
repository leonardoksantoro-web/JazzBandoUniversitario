"""Albo Unirc: protocollo.unirc.it/albo/ (albo Titulus di Cineca; il parser sta in unife.py).
La sezione "Bandi di concorso" sta su portaleamministrazionetrasparente.it, che ha un controllo anti-bot: non si usa."""
from unife import titulus

SLUG = 'unirc'
ENTE = 'Università Mediterranea di Reggio Calabria'


def raccogli(oggi):
    return titulus('protocollo.unirc.it', SLUG, ENTE, 'Albo Unirc', oggi)
