# JazzBandoUniversitario

JazzBandoUniversitario raccoglie in un solo posto i bandi aperti di tutte le università italiane: dottorati, post-doc, contratti di ricerca, RTT, docenza, tutorato e altro. Si filtra per tipo, regione (anche dalla mappa), ateneo, area e dipartimento. I bandi scaduti spariscono da soli. È gratuito, open source e non serve un account.

## Come funziona

```
fonti ──► n8n (scraping ogni giorno alle 10) ──► webhook JSON ──► sito statico (index.html)
                                   ▲
script locale (PICA, albi bloccati) ┘   + copia offline in data/bandi.js
```

| Fonte | Cosa copre | Come |
|---|---|---|
| [Portale bandi MUR](https://bandi.mur.gov.it) | dottorati, assegni, contratti e incarichi di ricerca, post-doc, RTT/RTD, professori, tecnologi | n8n legge gli elenchi dei bandi aperti e la scheda di ogni bando nuovo |
| [PICA Cineca](https://pica.cineca.it) | i bandi di circa 70 atenei, compresi tutorato, didattica e personale tecnico-amministrativo | script locale: PICA blocca gli IP dei server |
| [bandiuniversita.it](https://www.bandiuniversita.it) | gli incarichi non pubblicati sul MUR, segnalati a mano | API REST di WordPress |
| Albi d'ateneo in Python (`scraper/albi-py/`) | 78 atenei in più (Nord, Centro, Sud, isole, private e telematiche), le pagine dei dottorati di 6 atenei (`*-dottorato.py`) e i bandi dei dipartimenti di Torino, Vanvitelli e Genova (`*-dipartimenti.py`), letti con [Scrapling](https://github.com/D4Vinci/Scrapling) | solo dal PC: `aggiorna.js` li lancia con `uv` e li manda a n8n con `--invia` |
| Albi d'ateneo (`scraper/albi/`) | tutorato, didattica integrativa, docenza a contratto, borse, collaborazioni pubblicati solo sul sito dell'ateneo. Oggi 14 atenei: Bologna, Padova, Milano, Milano-Bicocca, Politecnico di Milano, Sapienza, Tor Vergata, Federico II, Palermo, Torino, Politecnico di Torino, Firenze, Pisa, Genova | un file per ateneo; n8n li legge tutti, lo script locale manda quelli che bloccano gli IP dei server (oggi Milano e Milano-Bicocca) |

I bandi presenti su più fonti vengono uniti quando coincidono ateneo, scadenza, tipo e settori.

## Usarlo

- **Sito**: online su https://leonardoksantoro-web.github.io/JazzBandoUniversitario/, oppure apri `index.html` (funziona anche con doppio clic, senza server). Mostra subito la copia locale, poi carica i dati live da n8n.
- **Aggiornare la copia locale e mandare PICA a n8n**: `node scraper/aggiorna.js --invia` (richiede Node 18+ e il token in `.env`).
- **Aggiornare gli elenchi dei filtri** (settori concorsuali GSD, SSD e dipartimenti): `node scraper/riferimenti.js`. Fonti: cercauniversita.mur.gov.it per i settori 2024, IndicePA (open data CC BY 4.0) per i dipartimenti degli atenei statali. Cambiano di rado: basta rilanciarlo ogni qualche mese.
- **Leggere i PDF dei bandi** senza tipo o senza settore: `aggiorna.js` apre il PDF (o la pagina del bando e il suo primo allegato) in memoria, senza salvarlo, e lo converte in testo con [anydoc](https://github.com/firecrawl/anydoc) di Firecrawl. Se è una scansione, l'OCR passa da Firecrawl Parse (`ocr: 'hosted'`, gratuito senza account; con `FIRECRAWL_API_KEY` i limiti sono più alti), al massimo 60 per giro. Ne ricava tipo, SSD, dipartimento e area, mai sovrascrivendo i dati già noti. `--pdf N` limita i bandi letti per giro (default 300); le letture restano in `scraper/.cache-pdf.json` e con `--invia` vanno anche a n8n. Prima volta: `npm install`.
- **Doppioni tra fonti**: lo stesso bando da MUR, PICA, albi e bandiuniversita.it si unisce se ateneo, scadenza, tipo e SSD coincidono. Se a uno dei due manca l'SSD, `scraper/doppioni.js` apre entrambi e li unisce solo con una prova nel testo (stesso link specifico, titolo contenuto nell'altro, stessi SSD, stesso codice o decreto in testa al bando); senza prova restano entrambi. Non cancella nulla; le coppie confermate vanno a n8n e gli esiti restano in `scraper/.cache-doppioni.json`. La LUM legge la scadenza dai decreti scansionati con l'OCR locale (`_pdf.scadenza_pdf(url, ocr=True)`, esiti in `scraper/albi-py/.cache-scadenze.json`).
- **Dati personali**: la copia in `data/` versionata su GitHub non contiene referenti, email di contatto né descrizioni; il sito li mostra dai dati serviti da n8n.
- **Albi Python**: `uv run --no-project --with "scrapling[fetchers]" --with tzdata python scraper/albi-py/run.py [slug ...]` stampa i bandi in JSON (con `--with pymupdf` per gli atenei che scrivono la scadenza solo nel PDF: `_pdf.py`, solo PDF con testo); IUL e GSSI hanno la catena SSL incompleta e usano l'intermedio ufficiale in `albi-py/certs/`, con la verifica sempre attiva; `node scraper/prova-albo.js <slug>` prova un albo JS o Python. Formato di un albo nella docstring di `run.py`. Gli atenei con captcha o anti-bot sono in `atenei-captcha.md`: le protezioni non si aggirano.
- **Albi dal PC** (siti che bloccano gli IP dei server, oggi Roma Tre e Cassino): `node scraper/albi-pc.js`. Manda a n8n solo quegli albi; n8n sostituisce solo gli albi letti in ogni invio, quindi PC e server non si cancellano a vicenda.
- **Test dei parser**: `node scraper/test.js`

## Installare il proprio n8n

1. Lancia `node n8n/build-workflow.js`: genera `n8n/workflow.json` dal codice in `scraper/core.js`.
2. Importa il file in n8n (*Import from file*). Crea una credenziale *Header Auth* con nome `x-jazzbando-token` e un valore segreto, poi assegnala ai webhook `jazzbando-aggiorna` e `jazzbando-ingest`.
3. Attiva il workflow. Chiama `GET /webhook/jazzbando-aggiorna`, con l'header, per la prima raccolta.
4. In `app.js` imposta `FONTE_LIVE` sull'URL del tuo `GET /webhook/jazzbando`.

## File

| Percorso | Ruolo |
|---|---|
| `scraper/core.js` | parser e normalizzazione: atenei, regioni, tipi, aree CUN, SSD. Gira sia in Node sia in n8n |
| `scraper/aggiorna.js` | raccolta locale e invio di PICA |
| `scraper/arricchisci.js` | lettura dei PDF (testo e OCR) per i bandi senza tipo o settore |
| `scraper/ssd-2015-2024.json` | conversione dei settori vecchi (2015) nei nuovi (2024) |
| `scraper/riferimenti.js` | elenchi per i filtri: GSD, SSD, dipartimenti (scrive `data/riferimenti.js`) |
| `n8n/build-workflow.js` | genera il workflow n8n |
| `index.html` · `style.css` · `app.js` | il sito, senza build |
| `data/bandi.js` | copia offline dei bandi |

## Limiti noti

- Il referente (nome e cognome) di solito sta solo nel PDF del bando. Il sito lo mostra quando la fonte lo riporta, e non lo inventa.
- Il dipartimento è noto per circa 1 bando su 5. L'elenco ufficiale dei dipartimenti copre 44 atenei statali (IndicePA): per i non statali il menu mostra solo i dipartimenti citati nei bandi.
- Il settore concorsuale (GSD) si ricava dal settore nuovo (es. IINF-05/A). I settori vecchi (es. SECS-P/01) si convertono nei nuovi con `scraper/ssd-2015-2024.json`, ricavata dalla tabella di conversione pubblicata da Ca' Foscari e controllata sull'elenco MUR: un settore vecchio diviso in più nuovi compare sotto tutti.
- Gli albi coprono 73 atenei (14 in JavaScript, 59 in Python). Quelli esclusi e il motivo sono in `atenei-captcha.md`. Per aggiungere un ateneo basta un file in `scraper/albi/` (formato nel file `index.js`) e la prova `node scraper/prova-albo.js <slug>`.
- Per Padova, Politecnico di Milano, Firenze e Palermo la scadenza è la fine della pubblicazione all'albo: nelle verifiche coincideva con quella del bando, ma fa fede il PDF.
- Gli albi bloccati dal server (Milano, Milano-Bicocca) e PICA si aggiornano solo quando gira `node scraper/aggiorna.js --invia`.

Fa fede solo il bando pubblicato dall'ateneo.

## Licenza e fonti

Codice con licenza MIT (vedi `LICENSE`). Elenco dei dipartimenti da IndicePA (AgID), licenza CC BY 4.0. Settori GSD e SSD dal MUR (cercauniversita.mur.gov.it). Sito pubblicato con GitHub Pages: https://leonardoksantoro-web.github.io/JazzBandoUniversitario/
