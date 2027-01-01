"""Gestisce i tool da utilizzare con il server MCP.

Import: mcp_server.function
Non conosce: l'applicazione, l'harness, il database, il modello
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from datetime import date
from assistant.mcp_server import function

server = MCPServer("pw26")
SOLA_LETTURA = ToolAnnotations(read_only_hint=True)
SCRITTURA = ToolAnnotations(read_only_hint=False, destructive_hint=False)

@server.tool(annotations=SOLA_LETTURA)
def calcola_riempimento() -> dict:
    """Calcola per quanti turni il programma dà lavoro alla linea e dice se raggiunge la soglia di riempimento dello scenario in vigore. La soglia è il lavoro minimo che la linea deve avere davanti: superarla è un bene e non vuol dire che la linea è satura. Non dice se c'è posto per un nuovo ordine."""
    try:
        return function.calcola_riempimento()
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SOLA_LETTURA)
def leggi_programma() -> dict:
    """Elenca gli ordini in programma, in sequenza, esponendo i dettagli di produzione come dizionario. Non calcola il riempimento e non basta per dire se il programma è pieno."""
    try:
        return {"programma": function.leggi_programma()}
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SOLA_LETTURA)
def cerca_articoli_per_nome(testo: str) -> dict:
    """Cerca gli articoli il cui nome corrisponde alle parole usate dal Supervisore (serie, colore o tutti e due). Se non ne trova uno solo, chiedi chiarimenti: non scegliere tu."""
    try:
        return {"articoli": function.cerca_articoli_per_nome(testo)}
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SOLA_LETTURA)
def leggi_articolo(codice_articolo: str) -> dict:
    """Legge giacenza, giacenza minima e ordini a programma di un articolo, in metri quadri. Il codice si ottiene con cerca_articoli_per_nome."""
    try:
        return function.leggi_articolo(codice_articolo)
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SOLA_LETTURA)
def calcola_produzione_articolo(codice_articolo: str, quantita_mq: int, data_limite: date) -> dict:
    """Calcola come coprire una richiesta di materiale: con la giacenza oppure con un LOTTO nuovo, e se la ROTAZIONE va programmata o cambiata. Usalo per ogni richiesta di materiale con una quantità, anche quando la giacenza sembra sufficiente: non fare il conto da solo. La data limite è nel formato AAAA-MM-GG: se il Supervisore non l'ha detta, chiedila e non sceglierla tu. Il codice si ottiene con cerca_articoli_per_nome. Non modifica i dati e non registra la richiesta: riferisci il campo azione come cosa da fare, non come cosa fatta. Negli ordini, codice_ordine null indica un ordine nuovo, che non è ancora a programma: posizione_programma è il posto che prenderebbe."""
    try:
        return function.calcola_produzione_articolo(codice_articolo, quantita_mq, data_limite)
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SOLA_LETTURA)
def calcola_data(codice_articolo: str, quantita_mq: int, data_limite: date) -> dict:
    """Calcola quando finirebbe la produzione di un LOTTO nuovo e con quanti giorni di ritardo sulla data limite: 0 vuol dire in orario. Chiamalo sempre dopo calcola_produzione_articolo quando tra gli ordini c'è un LOTTO, con la quantità di quel LOTTO e la stessa data limite, prima di rispondere. Non chiamarlo se la giacenza copre la richiesta, né per una ROTAZIONE. Nella risposta riporta sempre la data prevista e l'eventuale ritardo. Non modifica i dati: il LOTTO non è ancora a programma."""
    try:
        the_dict = function.calcola_data(codice_articolo, quantita_mq, data_limite)
        the_dict['data_prevista'] = the_dict['data_prevista'].strftime('%Y-%m-%d %H:%M')
        return the_dict
    except ValueError as errore:
        raise ToolError(str(errore)) from errore


@server.tool(annotations=SCRITTURA)
def scrivi_proposta(codice_articolo: str, quantita_mq: int, data_limite: date) -> dict:
    """Registra come proposta in attesa il modo di coprire una richiesta di materiale: il Supervisore la vedrà e deciderà se accettarla. È l'ultimo tool da chiamare, dopo calcola_produzione_articolo e, se tra gli ordini c'è un LOTTO, dopo calcola_data. Usalo per ogni richiesta di materiale di cui conosci articolo, quantità e data limite, senza chiedere conferma: la conferma è la decisione del Supervisore sulla proposta. Passa la quantità chiesta dal Supervisore, non quella del LOTTO, e la stessa data limite: il calcolo lo rifà il tool. Non usarlo per una domanda che non chiede materiale. Non cambia né il programma né la giacenza."""
    try:
        proposta = function.scrivi_proposta(codice_articolo, quantita_mq, data_limite)
        proposta['data_modifica'] = proposta['data_modifica'].strftime('%Y-%m-%d %H:%M')
        return proposta
    except ValueError as errore:
        raise  ToolError(str(errore)) from errore
if __name__ == "__main__":
    server.run()