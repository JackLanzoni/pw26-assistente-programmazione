"""Letture e calcoli sul programma di produzione.

Importa: database.manager
Non conosce: MCP, il modello, il database
"""
from assistant.database import manager


def calcola_durata_produzione(ordine):
    """Restituisce i minuti di produzione di un ordine, senza i cambi."""
    