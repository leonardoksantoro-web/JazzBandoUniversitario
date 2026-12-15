# DISATTIVATO (2026-12-15): il robots.txt di UniUPO vieta i bot AI (ClaudeBot, anthropic-ai). Il nome con _ lo esclude da run.py; si riattiva rinominandolo uniupo.py se il proprietario lo decide.
"""Albo UniUPO: titulus-unipmn.cineca.it (Titulus Cineca), scadenza = fine pubblicazione. Motore in unibg.titulus()."""
from unibg import titulus

SLUG = 'uniupo'
ENTE = "Università del Piemonte Orientale"


def raccogli(oggi):
    return titulus('https://titulus-unipmn.cineca.it/albo/viewer?view=html', SLUG, ENTE, 'Albo UniUPO', oggi, mio=r'piemonte|upo')
