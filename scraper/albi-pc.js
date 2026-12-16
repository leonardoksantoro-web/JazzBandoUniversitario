// Albi che bloccano gli IP dei server (n8n e VPS Oracle) ma rispondono da una connessione di casa.
// Uso: node scraper/albi-pc.js [slug ...]   (default: ALBI_PC qui sotto). Lo lancia ogni giorno un'attività pianificata di Windows.
// Manda a n8n solo questi albi: n8n sostituisce solo gli slug letti bene e tiene gli altri (quelli della VPS).
const fs = require('fs');
const path = require('path');
const c = require('./core');
const { albiPython } = require('./albi-python');
const ALBI_PC = ['uniroma3', 'unicas'];

const envFile = path.join(__dirname, '..', '.env');
if (fs.existsSync(envFile)) for (const r of fs.readFileSync(envFile, 'utf8').split(/\r?\n/)) { const m = r.match(/^(\w+)=(.*)$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim(); }
const N8N = process.env.JAZZBANDO_N8N || 'https://n8n.srv1645737.hstgr.cloud/webhook/jazzbando';

(async () => {
  const slugs = process.argv.slice(2).length ? process.argv.slice(2) : ALBI_PC;
  const r = albiPython(slugs);
  const ok = Object.entries(r.fonti).filter(([, v]) => v.ok).map(([k]) => k.slice(5));
  const bandi = c.soloAttivi(r.bandi.map(c.bando), c.oggiRoma());
  console.log(new Date().toISOString(), JSON.stringify(r.fonti));
  if (!ok.length) throw new Error('nessun albo letto: niente da inviare');
  const res = await fetch(N8N + '-ingest', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-jazzbando-token': process.env.JAZZBANDO_INGEST_TOKEN || '' }, body: JSON.stringify({ fonte: 'ALBI', bandi, albi: ok }) });
  console.log('albi dal PC inviati a n8n:', bandi.length, 'risposta', res.status, await res.text());
  if (!res.ok) process.exit(1);
})().catch(e => { console.error('ERRORE', e.message); process.exit(1); });
