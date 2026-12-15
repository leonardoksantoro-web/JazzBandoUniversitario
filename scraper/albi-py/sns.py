"""Albo SNS: titulus-sns.cineca.it/albo/ (albo Titulus della Scuola Normale; il parser sta in unife.py)."""
from unife import titulus

SLUG = 'sns'
ENTE = 'Scuola Normale Superiore'


def raccogli(oggi):
    return titulus('titulus-sns.cineca.it', SLUG, ENTE, 'Albo SNS', oggi)
