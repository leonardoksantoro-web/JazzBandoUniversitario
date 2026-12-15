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
| Albi d'ateneo (`scraper/albi/`) | tutorato, didattica integrativa, docenza a contratto, borse, collaborazioni pubblicati solo sul sito dell'ateneo. Oggi 14 atenei: Bologna, Padova, Milano, Milano-Bicocca, Politecnico di Milano, Sapienza, Tor Vergata, Federico II, Palermo, Torino, Politecnico di Torino, Firenze, Pisa, Genova | un file per ateneo; n8n li legge tutti, lo script locale manda quelli che bloccano gli IP dei server (oggi Milano e Milano-Bicocca) |

I bandi presenti su più fonti vengono uniti quando coincidono ateneo, scadenza, tipo e settori.

## Usarlo

- **Sito**: apri `index.html` (funziona anche con doppio clic, senza server). Mostra subito la copia locale, poi carica i dati live da n8n.
- **Aggiornare la copia locale e mandare PICA a n8n**: `node scraper/aggiorna.js --invia` (richiede Node 18+ e il token in `.env`).
- **Aggiornare gli elenchi dei filtri** (settori concorsuali GSD, SSD e dipartimenti): `node scraper/riferimenti.js`. Fonti: cercauniversita.mur.gov.it per i settori 2024, IndicePA (open data CC BY 4.0) per i dipartimenti degli atenei statali. Cambiano di rado: basta rilanciarlo ogni qualche mese.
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
| `scraper/riferimenti.js` | elenchi per i filtri: GSD, SSD, dipartimenti (scrive `data/riferimenti.js`) |
| `n8n/build-workflow.js` | genera il workflow n8n |
| `index.html` · `style.css` · `app.js` | il sito, senza build |
| `data/bandi.js` | copia offline dei bandi |

## Limiti noti

- Il referente (nome e cognome) di solito sta solo nel PDF del bando. Il sito lo mostra quando la fonte lo riporta, e non lo inventa.
- Il dipartimento è noto per circa 1 bando su 5. L'elenco ufficiale dei dipartimenti copre 44 atenei statali (IndicePA): per i non statali il menu mostra solo i dipartimenti citati nei bandi.
- Il settore concorsuale (GSD) si ricava dal settore nuovo (es. IINF-05/A). I settori vecchi (es. SECS-P/01) non hanno ancora la tabella di conversione.
- Gli albi coprono 14 atenei. Bari è escluso: il sito ha una protezione anti-bot (captcha). Per aggiungere un ateneo basta un file in `scraper/albi/` (formato nel file `index.js`) e la prova `node scraper/prova-albo.js <slug>`.
- Per Padova, Politecnico di Milano, Firenze e Palermo la scadenza è la fine della pubblicazione all'albo: nelle verifiche coincideva con quella del bando, ma fa fede il PDF.
- Gli albi bloccati dal server (Milano, Milano-Bicocca) e PICA si aggiornano solo quando gira `node scraper/aggiorna.js --invia`.

Fa fede solo il bando pubblicato dall'ateneo.
