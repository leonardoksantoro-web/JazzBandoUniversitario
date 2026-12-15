// Raccolta in locale: node scraper/aggiorna.js [--invia]
// Scrive data/bandi.json e data/bandi.js (copia offline per il sito).
// --invia: manda i bandi PICA al workflow n8n (PICA blocca gli IP dei server, non quelli di casa).
const fs = require('fs');
const path = require('path');
const { raccogli } = require('./core');

// Il token sta in .env (JAZZBANDO_INGEST_TOKEN=...), mai nel codice.
const envFile = path.join(__dirname, '..', '.env');
if (fs.existsSync(envFile)) for (const r of fs.readFileSync(envFile, 'utf8').split(/\r?\n/)) { const m = r.match(/^(\w+)=(.*)$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim(); }
const N8N = process.env.JAZZBANDO_N8N || 'https://n8n.srv1645737.hstgr.cloud/webhook/jazzbando';
const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 JazzBandoUniversitario', 'Accept-Language': 'it-IT,it;q=0.9' };

async function get(url) {
  const r = await fetch(url, { headers: UA, signal: AbortSignal.timeout(60000) });
  if (!r.ok) throw new Error(`HTTP ${r.status} su ${url}`);
  return (r.headers.get('content-type') || '').includes('json') ? r.json() : r.text();
}

(async () => {
  const cacheFile = path.join(__dirname, '.cache-dettagli.json');
  const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, 'utf8')) : {};
  const out = await raccogli(get, { cache, maxDettagli: 2000 });
  fs.writeFileSync(cacheFile, JSON.stringify(cache));
  const dir = path.join(__dirname, '..', 'data');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'bandi.json'), JSON.stringify(out));
  fs.writeFileSync(path.join(dir, 'bandi.js'), 'window.JAZZBANDO_SNAPSHOT=' + JSON.stringify(out) + ';\n');
  console.log(out.oggi, 'bandi attivi:', out.bandi.length, JSON.stringify(out.fonti));

  if (process.argv.includes('--invia')) {
    const pica = out.bandi.filter(b => b.fonte === 'PICA');
    const r = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'PICA', bandi: pica }) });
    console.log('inviati a n8n:', pica.length, 'risposta', r.status, await r.text());
  }
})().catch(e => { console.error(e); process.exit(1); });
