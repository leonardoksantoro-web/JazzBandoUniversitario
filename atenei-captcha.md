# Atenei con captcha o protezione anti-bot

Questi atenei proteggono il sito dei bandi con un captcha o un sistema anti-bot. JazzBandoUniversitario non aggira queste protezioni, quindi i loro bandi arrivano solo dalle fonti nazionali (portale MUR, PICA Cineca) e non dall'albo dell'ateneo.

| Ateneo | Pagina | Protezione | Verificato il |
|---|---|---|---|
| Università di Bari Aldo Moro | albo online | captcha anti-bot | 2026-12-15 |
| Uninettuno | pagina bandi | pagina di verifica anti-bot (HTTP 202) | 2026-12-15 |
| Università del Salento | albo online e portale trasparenza | robots.txt vieta l'albo; il portale trasparenza risponde 428 con controllo anti-bot | 2026-12-15 |
| Università della Calabria, Mediterranea di Reggio Calabria, Basilicata | sezione "Bandi di concorso" del portale trasparenza (patisweb) | controllo anti-bot (HTTP 428); si legge solo l'albo Titulus, copertura parziale | 2026-12-15 |
| Università di Chieti-Pescara | albo ufficiale (albotelematicoisweb) | verifica "sei umano"; si leggono gli elenchi su unich.it | 2026-12-15 |
| Scuola Normale Superiore | portale trasparenza | controllo anti-bot (HTTP 428); si legge solo l'albo Titulus | 2026-12-15 |

## Non raccolti per altri motivi (non captcha)

| Ateneo | Motivo | Verificato il |
|---|---|---|
| Università per Stranieri di Siena | il sito dei bandi (online.unistrasi.it) non risponde | 2026-12-15 |
| Università eCampus | robots.txt vieta la cartella dei PDF dei bandi; arriva da PICA | 2026-12-16 |
| Università Pegaso | solo manifestazioni di interesse permanenti, senza scadenza; arriva da PICA | 2026-12-16 |
| Universitas Mercatorum | scadenze in tabella, nessun bando aperto oggi; i concorsi docenti arrivano da PICA | 2026-12-16 |
| Università Niccolò Cusano | nessun elenco di bandi propri | 2026-12-16 |

## Bloccati solo dai server (non captcha)

Il giro giornaliero gira su due server: n8n (Hostinger) e una VPS Oracle in Italia, che lancia `node scraper/aggiorna.js --invia`. Alcuni siti bloccano gli IP dei server ma funzionano da una connessione di casa. Il blocco non si aggira: Roma Tre e Cassino li legge `node scraper/albi-pc.js` da un PC con connessione di casa.

| Ateneo | Server bloccato | Funziona da | Verificato il |
|---|---|---|---|
| Università di Milano | n8n (403) | VPS Oracle, PC | 2026-12-15 |
| Università di Milano-Bicocca | n8n (403) | VPS Oracle, PC | 2026-12-15 |
| Università Roma Tre | n8n e VPS Oracle (403) | PC | 2026-12-16 |
| Università di Cassino e del Lazio Meridionale | VPS Oracle (pagina senza l'elenco dei concorsi) | PC | 2026-12-16 |

Se un ateneo toglie la protezione o pubblica i bandi in un formato aperto (API, feed RSS), si può aggiungere un albo in `scraper/albi/` (JavaScript) o `scraper/albi-py/` (Python con Scrapling).
