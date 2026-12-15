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
| IUL Università Telematica | certificato SSL non valido: non si disattiva la verifica | 2026-12-15 |
| Gran Sasso Science Institute | certificato SSL incompleto e nessun albo Titulus: non si disattiva la verifica | 2026-12-15 |
| Università del Piemonte Orientale | il robots.txt vieta i bot AI: albo disattivato in attesa di decisione | 2026-12-15 |

## Bloccati solo dai server (non captcha)

Questi siti rispondono 403 agli IP dei server (n8n) ma funzionano dal PC: i loro bandi arrivano con `node scraper/aggiorna.js --invia`.

| Ateneo | Verificato il |
|---|---|
| Università di Milano | 2026-12-15 |
| Università di Milano-Bicocca | 2026-12-15 |

Se un ateneo toglie la protezione o pubblica i bandi in un formato aperto (API, feed RSS), si può aggiungere un albo in `scraper/albi/` (JavaScript) o `scraper/albi-py/` (Python con Scrapling).
