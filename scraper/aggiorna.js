// Raccolta in locale: node scraper/aggiorna.js [--invia]
// Scrive data/bandi.json e data/bandi.js (copia offline per il sito).
// --invia: manda a n8n i bandi PICA e degli albi (alcuni siti bloccano gli IP dei server, non quelli di casa).
const fs = require('fs');
const path = require('path');
const { raccogli } = require('./core');
const { ALBI } = require('./albi');
const { arricchisci, applica } = require('./arricchisci');
const c = require('./core');
const { verifica } = require('./doppioni');
// --pdf N: quanti bandi nuovi leggere dal PDF in questo giro (default 300)
const MAX_PDF = process.argv.includes('--pdf') ? +process.argv[process.argv.indexOf('--pdf') + 1] : 300; // --pdf 0 = non leggere PDF

// Il token sta in .env (JAZZBANDO_INGEST_TOKEN=...), mai nel codice.
const envFile = path.join(__dirname, '..', '.env');
if (fs.existsSync(envFile)) for (const r of fs.readFileSync(envFile, 'utf8').split(/\r?\n/)) { const m = r.match(/^(\w+)=(.*)$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim(); }
const N8N = process.env.JAZZBANDO_N8N || 'https://n8n.srv1645737.hstgr.cloud/webhook/jazzbando';
const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 JazzBandoUniversitario', 'Accept-Language': 'it-IT,it;q=0.9' };

async function get(url, opt = {}) {
  const r = await fetch(url, { method: opt.method || 'GET', body: opt.body, headers: { ...UA, ...(opt.headers || {}) }, signal: AbortSignal.timeout(60000) });
  if (!r.ok) throw new Error(`HTTP ${r.status} su ${url}`);
  return (r.headers.get('content-type') || '').includes('json') ? r.json() : r.text();
}

(async () => {
  const cacheFile = path.join(__dirname, '.cache-dettagli.json');
  const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, 'utf8')) : {};
  const out = await raccogli(get, { cache, maxDettagli: 2000, fonti: ['MUR', 'bandiuniversita.it', 'PICA', 'Albi'], albi: ALBI });
  fs.writeFileSync(cacheFile, JSON.stringify(cache));
  // albi Python (Scrapling): solo sul PC; un errore qui non ferma il resto
  try {
    const py = require('./albi-python').albiPython();
    Object.assign(out.fonti, py.fonti);
    out.bandi = c.deduplica([...out.bandi, ...c.soloAttivi(py.bandi.map(c.bando), out.oggi)]).sort((x, y) => x.scadenza.localeCompare(y.scadenza));
  } catch (e) { out.fonti['Albi Python'] = { ok: false, errore: String(e.message).slice(0, 200) }; }
  const letti = await arricchisci(out.bandi, { UA, max: MAX_PDF });
  applica(out.bandi, letti);
  // con gli SSD letti dai PDF la deduplica riconosce altri doppioni; quelli ancora senza SSD li apre doppioni.js
  out.bandi = c.deduplica(out.bandi);
  const uguali = await verifica(out.bandi, { UA, dettaglio: process.argv.includes('--dettaglio') });
  out.bandi = c.deduplica(out.bandi, uguali);
  const dir = path.join(__dirname, '..', 'data');
  fs.mkdirSync(dir, { recursive: true });
  // la copia su GitHub non porta dati di persone (referente, email, descrizione che li cita): restano solo nei dati serviti da n8n
  const copia = JSON.stringify({ ...out, bandi: out.bandi.map(({ referente, contatto, descrizione, ...b }) => b) });
  fs.writeFileSync(path.join(dir, 'bandi.json'), copia);
  fs.writeFileSync(path.join(dir, 'bandi.js'), 'window.JAZZBANDO_SNAPSHOT=' + copia + ';\n');
  console.log(out.oggi, 'bandi attivi:', out.bandi.length, JSON.stringify(out.fonti));

  if (process.argv.includes('--invia')) {
    const pica = out.bandi.filter(b => b.fonte === 'PICA');
    const r = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'PICA', bandi: pica }) });
    console.log('inviati a n8n:', pica.length, 'risposta', r.status, await r.text());
    // quanto letto dai PDF (tipo, settori, dipartimento), solo per i bandi ancora aperti
    const vivi = new Set(out.bandi.map(b => b.id));
    const mappa = Object.fromEntries(Object.entries(letti).filter(([id, e]) => vivi.has(id) && !e.errore && (e.tipo || e.ssd?.length || e.dipartimento || e.area)).map(([id, e]) => [id, { tipo: e.tipo, ssd: e.ssd, dipartimento: e.dipartimento, area: e.area }]));
    const r3 = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'PDF', mappa }) });
    console.log('letture PDF inviate a n8n:', Object.keys(mappa).length, 'risposta', r3.status, await r3.text());
    const r4 = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'DOPPIONI', uguali }) });
    console.log('doppioni confermati inviati a n8n:', Object.keys(uguali).length / 2, 'risposta', r4.status, await r4.text());
    // albi d'ateneo: n8n usa solo quelli che dal server falliscono (IP bloccato)
    const albi = out.bandi.filter(b => b.id.startsWith('albo-'));
    const r2 = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'ALBI', bandi: albi, albi: Object.entries(out.fonti).filter(([k, v]) => k.startsWith('Albo ') && v.ok).map(([k]) => k.slice(5)) }) });
    console.log('albi inviati a n8n:', albi.length, 'risposta', r2.status, await r2.text());
  }
})().catch(e => { console.error(e); process.exit(1); });
