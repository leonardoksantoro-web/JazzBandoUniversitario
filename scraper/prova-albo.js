// Prova un albo d'ateneo: node scraper/prova-albo.js <slug> (JS in scraper/albi/ o Python in scraper/albi-py/)
// Scarica davvero, normalizza con core.bando() e stampa un riassunto. Non scrive niente.
const { ALBI } = require('./albi');
const { albiPython } = require('./albi-python');
const fs = require('fs');
const path = require('path');
const { bando, soloAttivi, oggiRoma, TIPI } = require('./core');
const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 JazzBandoUniversitario', 'Accept-Language': 'it-IT,it;q=0.9' };
async function get(url, opt = {}) {
  const r = await fetch(url, { method: opt.method || 'GET', body: opt.body, headers: { ...UA, ...(opt.headers || {}) }, signal: AbortSignal.timeout(60000) });
  if (!r.ok) throw new Error(`HTTP ${r.status} su ${url}`);
  return (r.headers.get('content-type') || '').includes('json') ? r.json() : r.text();
}
(async () => {
  const slug = process.argv[2];
  let albo = ALBI.find(a => a.slug === slug);
  const oggi = oggiRoma();
  const t0 = Date.now();
  let grezzi;
  if (albo) grezzi = await albo.raccogli(get, oggi);
  else if (fs.existsSync(path.join(__dirname, 'albi-py', slug + '.py'))) {
    const r = albiPython([slug]);
    const st = r.fonti['Albo ' + slug];
    if (!st || !st.ok) throw new Error('albo Python fallito: ' + JSON.stringify(st));
    grezzi = r.bandi;
    albo = { ente: (grezzi[0] && grezzi[0].ente) || slug };
  } else throw new Error('albo non trovato: ' + slug);
  const bandi = soloAttivi(grezzi.map(bando), oggi);
  const ids = new Set(bandi.map(b => b.id));
  if (ids.size !== bandi.length) throw new Error('id duplicati');
  for (const b of bandi) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(b.scadenza)) throw new Error('scadenza non valida: ' + JSON.stringify(b));
    if (!/^https?:\/\//.test(b.url)) throw new Error('url non valido: ' + JSON.stringify(b));
    if (!TIPI.includes(b.tipo)) throw new Error('tipo fuori elenco: ' + b.tipo);
  }
  const perTipo = {};
  for (const b of bandi) perTipo[b.tipo] = (perTipo[b.tipo] || 0) + 1;
  console.log(`${albo.ente}: ${grezzi.length} grezzi, ${bandi.length} aperti, ${Date.now() - t0} ms`, perTipo);
  console.log(JSON.stringify(bandi.slice(0, 3), null, 1));
})().catch(e => { console.error('ERRORE', e.message); process.exit(1); });
