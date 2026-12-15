---
version: 1
slug: "index-html"
primary_target: "index.html"
related_targets: []
---

# Surface brief: index.html (ricerca bandi)

Scope: unica pagina dell'app, modalità Operate. Pubblico: dottorandi e post-doc che cercano il prossimo contratto. Compito: trovare i bandi attivi per tipo, regione, ateneo, area, dipartimento; aprire il dettaglio; andare al bando ufficiale prima della scadenza.

## Direction contract

THESIS: L'albo ufficiale finalmente leggibile: ogni bando ha protocollo, timbro di scadenza e fonte, come nell'albo d'ateneo, ma ordinato per tempo rimasto. Rifiuta il job board a card bianche con filtri in sidebar e il portale PA illeggibile.

OWN-WORLD: Testata in blu istituzionale pieno (#0b3d6e) che porta nome e ricerca; fondo bianco con fasce azzurro carta (#e6eef6) per le zone di lavoro; inchiostro quasi nero; rosso timbro (#b3261e) riservato a scadenze entro 7 giorni. Timbro della scadenza: data in cifre tabulari dentro un riquadro con bordo doppio, leggermente ruotato solo nel dettaglio. Protocollo in maiuscoletto con numero progressivo. Filetti da 1px, niente ombre.

STORY: Il ricercatore capisce in un colpo quanti bandi sono aperti e dove; filtra per tipo con chip, restringe per regione dalla mappa o dal select, apre un bando e vede tutto ciò che la fonte dice (e cosa manca); clicca "Vai al bando ufficiale".

FIRST VIEWPORT: Testata blu: nome, conteggio "1.450 bandi aperti · aggiornato alle 17:46", campo di ricerca grande. Sotto, riga di chip dei tipi raggruppati in famiglie (Ricerca, Dottorato, Docenza, Ruolo, Altro) e select regione/ateneo/area. Corpo a due colonne: elenco a sinistra (righe: timbro giorni rimasti, titolo, ateneo · dipartimento, tipo, regione), mappa d'Italia a destra fissa con conteggi per regione. Dettaglio in pannello laterale che copre la mappa. Azione primaria: la ricerca; secondaria: righe cliccabili.

FORM: Albo ufficiale, candidata grounded 3 del giro "safer" scelta dall'utente; seed:5df32dc78b7dde5a. Mossa firma: il timbro di scadenza sulla riga (giorni rimasti, rosso sotto 7).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
