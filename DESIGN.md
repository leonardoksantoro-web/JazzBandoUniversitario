---
name: Jazz
description: Una famiglia di app open source sotto un'etichetta sola. App di lavoro pulite, il jazz vive nel blu Blue Note e nell'etichetta del disco.
colors:
  blu-note: "#0f4c9c"
  blu-notte: "#0a2e5c"
  blu-medio: "#2f6aa3"
  blu-tinta: "#e8eff9"
  blu-filo: "#c9d8ee"
  su-blu: "#ffffff"
  su-blu-2: "#b9cbe6"
  fuoco-su-blu: "#f0b323"
  bianco: "#ffffff"
  carta: "#f7f8fa"
  inchiostro: "#121418"
  inchiostro-2: "#5c6169"
  filetto: "#e3e6ea"
  filetto-2: "#d3d8de"
  urgente: "#b3261e"
  urgente-fondo: "#fbeceb"
  attenzione: "#9a5b00"
  attenzione-fondo: "#fdf1dc"
  fatto: "#1f7a4d"
  fatto-fondo: "#e6f3ec"
typography:
  display:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 650
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  body-small:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Instrument Sans, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.4
  catalogo:
    fontFamily: "IBM Plex Mono, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.3
rounded:
  xs: "4px"
  sm: "6px"
  md: "8px"
  pill: "999px"
  disco: "50%"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "44px"
  barra: "232px"
  riga: "44px"
  riga-densa: "34px"
components:
  barra-laterale:
    backgroundColor: "{colors.blu-note}"
    textColor: "{colors.su-blu}"
    width: "{spacing.barra}"
  app-voce:
    textColor: "{colors.su-blu}"
    rounded: "{rounded.md}"
    padding: "10px"
  app-voce-attiva:
    backgroundColor: "{colors.blu-notte}"
    textColor: "{colors.su-blu}"
  disco-marchio:
    backgroundColor: "{colors.blu-note}"
    textColor: "{colors.su-blu}"
    rounded: "{rounded.disco}"
    size: "46px"
  disco-app:
    backgroundColor: "{colors.su-blu}"
    textColor: "{colors.blu-note}"
    rounded: "{rounded.disco}"
    size: "28px"
  numero-catalogo:
    textColor: "{colors.su-blu-2}"
    typography: "{typography.catalogo}"
  primario:
    backgroundColor: "{colors.blu-note}"
    textColor: "{colors.su-blu}"
    rounded: "{rounded.sm}"
    height: "38px"
    padding: "0 16px"
  primario-hover:
    backgroundColor: "{colors.blu-notte}"
  secondario:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    rounded: "{rounded.sm}"
    height: "38px"
    padding: "0 14px"
  secondario-hover:
    backgroundColor: "{colors.carta}"
  fantasma:
    textColor: "{colors.inchiostro-2}"
    rounded: "{rounded.sm}"
    height: "32px"
    padding: "0 10px"
  cerca:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    rounded: "{rounded.md}"
    height: "40px"
    padding: "0 14px"
  scheda:
    textColor: "{colors.inchiostro-2}"
    typography: "{typography.label}"
    padding: "9px 14px"
  scheda-attiva:
    textColor: "{colors.blu-note}"
  pillola-tipo:
    backgroundColor: "{colors.blu-tinta}"
    textColor: "{colors.blu-notte}"
    typography: "{typography.body-small}"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
  filtro:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    rounded: "{rounded.pill}"
    height: "32px"
    padding: "0 12px"
  filtro-attivo:
    backgroundColor: "{colors.blu-note}"
    textColor: "{colors.su-blu}"
  riga:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    height: "{spacing.riga}"
  riga-selezionata:
    backgroundColor: "{colors.blu-tinta}"
  stato-urgente:
    backgroundColor: "{colors.urgente-fondo}"
    textColor: "{colors.urgente}"
    rounded: "{rounded.xs}"
    padding: "1px 8px"
  stato-attenzione:
    backgroundColor: "{colors.attenzione-fondo}"
    textColor: "{colors.attenzione}"
    rounded: "{rounded.xs}"
    padding: "1px 8px"
  stato-fatto:
    backgroundColor: "{colors.fatto-fondo}"
    textColor: "{colors.fatto}"
    rounded: "{rounded.xs}"
    padding: "1px 8px"
---

# Design System: Jazz

Questo file è lo stesso in ogni app della famiglia Jazz (JazzBandoUniversitario, JazzCRM, JazzGrant e le prossime). Si cambia in un posto e si copia negli altri. Le differenze tra app stanno solo nella sezione "Una app, un numero" in fondo.

## Overview

**Creative North Star: "L'etichetta del disco"**

Ogni app Jazz è un disco della stessa etichetta. Come per i dischi Blue Note, a cambiare è il contenuto: l'etichetta e il blu restano sempre gli stessi. Ogni app ha il suo numero di catalogo: JAZZ 001 è Bando Universitario, JAZZ 002 è CRM, JAZZ 003 è Grant.

Sono app di lavoro: chi le usa deve trovare subito la ricerca, i filtri e l'elenco, prima ancora di accorgersi dello stile. Il jazz sta in tre posti soli: la barra laterale blu, il disco del marchio e i numeri di catalogo. Il resto è un'app pulita, fatta come le migliori della categoria (Linear, Attio, everyapp): griglia allineata, filetti sottili, una scala tipografica vera.

Riferimenti di cura: everyapp.com per la famiglia di app sotto un marchio solo, Linear e Attio per le schermate dense. Non si copia il loro aspetto, si raggiunge il loro livello.

**Caratteristiche chiave:**
- Barra laterale blu Blue Note piena, sempre a sinistra, con il cambio app in alto.
- Fondo bianco, testo quasi nero, filetti grigi sottili.
- Un'etichetta tonda (il disco) come marchio, uguale in ogni app.
- I numeri di catalogo e gli identificativi sono in carattere monospazio.
- Rosso, ambra e verde compaiono solo quando c'è uno stato da segnalare.

## Colors

Il blu è uno solo, e fa due lavori: costruisce la struttura (la barra laterale) e indica cosa si può fare (azione principale, scheda attiva, selezione).

### Primary
- **Blu Note** (`#0f4c9c`): il blu delle copertine e delle etichette Blue Note. È il fondo della barra laterale e il colore dell'azione principale, della scheda attiva, dei filtri accesi e dei link.
- **Blu notte** (`#0a2e5c`): hover e pressione del blu, voce attiva nella barra, testo sopra la tinta azzurra.
- **Blu medio** (`#2f6aa3`): solo per serie di dati e mappe, mai per i controlli.
- **Tinta azzurra** (`#e8eff9`) e **filetto azzurro** (`#c9d8ee`): righe selezionate, pillole del tipo, fondi di sezione.

### Neutral
- **Bianco** (`#ffffff`): il fondo del lavoro.
- **Carta** (`#f7f8fa`): pannelli laterali di dettaglio, hover delle righe, fondo dei filtri.
- **Inchiostro** (`#121418`) e **inchiostro 2** (`#5c6169`): testo principale e testo secondario.
- **Filetto** (`#e3e6ea`) e **filetto 2** (`#d3d8de`): righe tra le voci, bordi di campi e pulsanti.
- **Su blu** (`#ffffff`) e **su blu 2** (`#b9cbe6`): testo sulla barra laterale, il secondo per numeri di catalogo e voci secondarie.

### Stati
- **Urgente** (`#b3261e` su `#fbeceb`): scadenza entro 7 giorni, errore che blocca, lead perso.
- **Attenzione** (`#9a5b00` su `#fdf1dc`): in ritardo, da controllare, dato mancante.
- **Fatto** (`#1f7a4d` su `#e6f3ec`): vinto, inviato, completato.
- **Fuoco su blu** (`#f0b323`): solo come anello di fuoco sopra la barra blu, dove il blu non si vedrebbe.

### Named Rules
**La regola del blu solo.** Tutto ciò che è interattivo e in evidenza è blu Note. Non ci sono secondi colori d'accento, viola, gradienti o blu diversi da app ad app.

**La regola degli stati.** Rosso, ambra e verde segnalano uno stato e nient'altro. Non si usano per decorare, per i pulsanti o per le categorie.

## Typography

**UI:** Instrument Sans (Google Fonts, licenza OFL), pesi 400, 500, 600 e 650.
**Catalogo:** IBM Plex Mono (licenza OFL), peso 500, solo per numeri di catalogo, identificativi, codici (SSD, CUP, decreti) e date in formato ISO.

Due famiglie, nessuna terza. I font si ospitano in locale nella cartella `assets/fonts/` di ogni app, così funzionano anche offline.

### Hierarchy
- **Display** (650, 1.75rem, -0.02em): il titolo della vista, uno per schermata ("Bandi aperti", "Lead", "Progetti").
- **Headline** (650, 1.25rem): il titolo di un dettaglio o di un pannello.
- **Title** (600, 0.9375rem): il titolo di una riga dell'elenco.
- **Body** (400, 0.9375rem, numeri tabellari): il testo delle celle e dei campi.
- **Body small** (400, 0.8125rem): testo secondario sotto i titoli delle righe.
- **Label** (500, 0.8125rem): schede, intestazioni di tabella, etichette dei campi. In minuscolo normale, mai tutto maiuscolo, mai spaziato.
- **Catalogo** (Plex Mono 500, 0.75rem): `JAZZ 001`, `JBU-4120`, `GIUR-06/A`, `2026-12-16`.

### Named Rules
**La regola dei numeri.** I numeri sono sempre tabellari (`font-variant-numeric: tabular-nums`), così le colonne di date, importi e conteggi stanno allineate.

**La regola della scala.** Nelle liste la gerarchia si fa con il peso e con il colore del testo, a una dimensione sola: titolo 600 in inchiostro, riga sotto 400 in inchiostro 2. Il testo grande è solo per il titolo della vista.

## Layout

- **Guscio:** barra laterale blu fissa a sinistra (232px), contenuto a destra con margini di 44px su desktop e 16px su mobile.
- **Barra laterale, dall'alto in basso:** il disco e la scritta Jazz, il cambio app (le app della famiglia, ognuna con il suo disco piccolo e il numero di catalogo), poi la navigazione dell'app corrente, poi in fondo le impostazioni.
- **Testata del contenuto:** titolo della vista e conteggio a sinistra, ricerca a destra, azione principale accanto alla ricerca.
- **Sotto la testata:** le schede (le viste o i tipi principali) su un filetto, poi i filtri come pillole, poi l'elenco o la tabella.
- **Dettaglio:** pannello a destra su fondo carta, largo 440px, oppure pagina intera su schermi stretti.
- **Ritmo:** scala di spaziatura 4, 8, 12, 16, 24, 32, 44 px; righe da 44px, righe dense da 34px (CRM).
- **Mobile, sotto 900px:** la barra laterale diventa una testata blu alta 56px con il disco, il nome dell'app e un menu; schede e filtri scorrono in orizzontale; il dettaglio apre a pagina intera.
- **Larghezza:** il contenuto si allarga fino a 1440px, oltre crescono i margini, non le colonne.

## Elevation & Depth

Piatto. Le separazioni si fanno con filetti di 1px e con fondi tonali (carta, tinta azzurra), mai con ombre. L'unica ombra ammessa è quella dei menu a comparsa e delle finestre di dialogo (`0 8px 24px rgba(18,20,24,.12)`), perché devono stare sopra il resto.

## Shapes

- Raggi: 4px per gli stati, 6px per pulsanti e campi, 8px per pannelli e voci della barra, pillole tonde per filtri e tipi.
- Il cerchio è riservato all'etichetta del disco: il marchio grande (46px) e i dischi delle app (28px). Nessun altro elemento è tondo, a parte le pillole.
- Niente schede dentro schede: un elenco è fatto di righe su fondo bianco separate da filetti, non di riquadri.

## Components

### Il disco
L'etichetta tonda è il marchio. Il marchio grande ha il cerchio blu, un anello bianco e il foro centrale; i dischi delle app sono bianchi con il centro blu. È un SVG unico, condiviso tra le app; cambia solo il numero di catalogo stampato accanto.

### Cambio app
In cima alla barra laterale: il disco piccolo, il nome dell'app e sotto il numero di catalogo in monospazio. L'app corrente ha il fondo blu notte. Ogni voce è un link vero all'altra app.

### Pulsanti
- **Primario:** blu Note pieno, testo bianco, 38px, raggio 6px. Uno solo per schermata.
- **Secondario:** bianco con bordo filetto 2, testo inchiostro.
- **Fantasma:** solo testo inchiostro 2, per azioni di riga.
- Fuoco: anello blu Note di 2px a 2px di distanza, istantaneo; sulla barra blu l'anello è giallo fuoco.

### Schede e filtri
- **Schede:** testo label in inchiostro 2; la scheda attiva è blu Note con una linea blu di 2px sotto.
- **Filtri:** pillole bianche con bordo filetto; il filtro acceso è blu Note pieno con testo bianco.

### Righe e tabelle
- Riga: titolo (title) e sotto la riga secondaria (body small); colonne allineate; filetto sotto ogni riga.
- Hover: fondo carta. Selezionata: tinta azzurra.
- Intestazioni di tabella in label inchiostro 2, ordinabili con una freccia accanto, mai in maiuscolo.
- Gli identificativi e i codici vanno nella colonna in monospazio.

### Pillole e stati
- Pillola del tipo: tinta azzurra, testo blu notte, tonda.
- Stati: rettangoli a raggio 4px con fondo chiaro e testo scuro dello stesso colore (urgente, attenzione, fatto). Il testo dice lo stato, il colore lo rinforza: mai solo colore.

### Campi
Bianchi, bordo filetto 2, raggio 6px, altezza 40px; etichetta sopra il campo, mai solo segnaposto. Errore sotto il campo, in rosso urgente.

## Do's and Don'ts

### Do:
- **Do** tenere la barra laterale blu e il cambio app identici in ogni app della famiglia.
- **Do** dare a ogni app il suo numero di catalogo e mostrarlo sotto il nome.
- **Do** scrivere codici, identificativi e date ISO in IBM Plex Mono.
- **Do** usare rosso, ambra e verde solo per gli stati, sempre con una parola che li dica.
- **Do** verificare il contrasto: testo inchiostro su bianco, bianco su blu Note, blu notte su tinta azzurra superano tutti 4,5:1.

### Don't:
- **Don't** introdurre un secondo colore d'accento, gradienti o un blu diverso in una singola app.
- **Don't** usare ombre per separare righe o pannelli: si usano filetti e fondi tonali.
- **Don't** usare etichette tutte maiuscole o spaziate, nemmeno nelle intestazioni di tabella.
- **Don't** trasformare il disco in decorazione: compare solo nel marchio e nel cambio app, non sullo sfondo, non nelle righe.
- **Don't** imitare copertine Blue Note vere (foto, titoli enormi, tipografia di Reid Miles): l'omaggio è il blu e l'etichetta, non la copia.
- **Don't** aggiungere un terzo font.

## Una app, un numero

| Numero | App | Cosa la distingue (entro le regole sopra) |
|---|---|---|
| JAZZ 001 | JazzBandoUniversitario | Elenco dei bandi; mappa d'Italia per regione nella scala di blu (dal `blu-tinta` al `blu-note`); stato urgente solo per le scadenze entro 7 giorni; sito statico, chi lo usa arriva senza account. |
| JAZZ 002 | JazzCRM | Righe dense da 34px; stati vinto (fatto), perso (urgente), in ritardo (attenzione); tema scuro ammesso, con gli stessi ruoli di colore. |
| JAZZ 003 | JazzGrant | Bandi europei, scadenze e partner; stato urgente per le scadenze vicine, attenzione per i documenti mancanti. |

Una nuova app prende il numero libero successivo (JAZZ 004) e una riga in questa tabella.
