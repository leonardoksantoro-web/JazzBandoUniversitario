// Genera n8n/workflow.json dal codice dello scraper: node n8n/build-workflow.js
// Il workflow si importa in qualsiasi n8n (Import from file). Poi: credenziale Header Auth sui due webhook protetti.
const fs = require('fs');
const path = require('path');

const core = fs.readFileSync(path.join(__dirname, '..', 'scraper', 'core.js'), 'utf8');
// Albi d'ateneo: ogni file chiama registraAlbo({...}) e si incolla così com'è.
const dirAlbi = path.join(__dirname, '..', 'scraper', 'albi');
const albi = fs.readdirSync(dirAlbi).filter(f => /^[a-z0-9-]+\.js$/.test(f) && f !== 'index.js').sort().map(f => fs.readFileSync(path.join(dirAlbi, f), 'utf8')).join('\n');
const CRED = process.env.JAZZBANDO_CRED_ID ? { httpHeaderAuth: { id: process.env.JAZZBANDO_CRED_ID, name: 'brain-jazzbando-ingest' } } : undefined;

const raccogliCode = `// Why Code: parsing HTML di tre fonti, dettagli in cache tra un giro e l'altro (static data), nessun nodo lo copre.
${core}
const ALBI = [];
const registraAlbo = a => ALBI.push(a);
${albi}
// ---- n8n: raccolta (pianificata o su richiesta) ----
const sd = $getWorkflowStaticData('global');
const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 JazzBandoUniversitario', 'Accept-Language': 'it-IT,it;q=0.9' };
const get = (url, opt = {}) => this.helpers.httpRequest({ url, method: opt.method || 'GET', body: opt.body, headers: { ...UA, ...(opt.headers || {}) }, timeout: 60000 });
sd.cache = sd.cache || {};
// PICA blocca gli IP dei server: lo raccoglie lo script locale e lo manda al webhook di ingest.
const r = await raccogli(get, { fonti: ['MUR', 'bandiuniversita.it', 'Albi'], cache: sd.cache, maxDettagli: 350, albi: ALBI });
const pica = soloAttivi(sd.pica || [], r.oggi);
const falliti = Object.entries(r.fonti).filter(([k, v]) => k.startsWith('Albo ') && !v.ok).map(([k]) => 'albo-' + k.slice(5) + '-');
// dal PC entrano gli albi falliti sul server e quelli che il server non ha (albi Python con Scrapling)
sd.albiServer = ALBI.map(a => 'albo-' + a.slug + '-');
const daPC = soloAttivi(sd.albiLocali || [], r.oggi).filter(b => falliti.some(p => b.id.startsWith(p)) || !sd.albiServer.some(p => b.id.startsWith(p)));
// SSD letti dai PDF (sd.extra) e doppioni aperti e confermati dalla VPS (sd.uguali): senza conferma restano entrambi
const ex = sd.extra || {};
const conSSD = b => (b.ssd || []).length || !(ex[b.id] && ex[b.id].ssd && ex[b.id].ssd.length) ? b : { ...b, ssd: ex[b.id].ssd };
const bandi = deduplica([...r.bandi, ...pica, ...daPC].map(conSSD), sd.uguali || {}).sort((a, b) => a.scadenza.localeCompare(b.scadenza));
const vivi = new Set(r.bandi.map(b => b.id));
for (const k of Object.keys(sd.cache)) if (!vivi.has(k)) delete sd.cache[k];
const fonti = { ...r.fonti, PICA: { ok: pica.length > 0, bandi: pica.length, ricevuto: sd.picaAggiornato || null } };
if (bandi.length) { sd.bandi = bandi; sd.aggiornato = r.aggiornato; sd.fonti = fonti; }
return [{ json: { aggiornato: r.aggiornato, totale: bandi.length, fonti } }];`;

const leggiCode = `// Why Code: legge lo static data del workflow, che nessun nodo espone.
const sd = $getWorkflowStaticData('global');
const oggi = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(new Date());
const ex = sd.extra || {};
// completa con le letture dei PDF senza sovrascrivere i dati della fonte
const bandi = (sd.bandi || []).filter(b => b.scadenza >= oggi).map(b => { const e = ex[b.id]; if (!e) return b; return { ...b, tipo: b.tipo === 'Altro' && e.tipo ? e.tipo : b.tipo, ssd: (b.ssd || []).length ? b.ssd : (e.ssd || []), dipartimento: b.dipartimento || e.dipartimento, area: b.area || e.area }; });
return [{ json: { aggiornato: sd.aggiornato || null, oggi, fonti: sd.fonti || {}, totale: bandi.length, bandi } }];`;

const ingestCode = `// Why Code: valida il payload esterno e lo scrive nello static data.
const sd = $getWorkflowStaticData('global');
const body = $json.body || {};
// PDF: quanto lo script locale ha letto nei bandi (tipo, settori, dipartimento, area), applicato quando si servono i dati
if (body.fonte === 'PDF' && body.mappa && typeof body.mappa === 'object') {
  const S = (v, n) => typeof v === 'string' ? v.slice(0, n) : null;
  const extra = {};
  for (const [id, e] of Object.entries(body.mappa).slice(0, 20000)) {
    if (typeof id !== 'string' || id.length > 200 || !e || typeof e !== 'object') continue;
    extra[id] = { tipo: S(e.tipo, 60), ssd: Array.isArray(e.ssd) ? e.ssd.filter(x => typeof x === 'string' && /^[A-Z-]{2,12}[/][0-9A-Z]{1,3}$/.test(x)).slice(0, 4) : [], dipartimento: S(e.dipartimento, 160), area: S(e.area, 120) };
  }
  sd.extra = extra;
  return [{ json: { ok: true, salvati: Object.keys(extra).length } }];
}
// DOPPIONI: coppie di bandi che la VPS ha aperto e trovato uguali ({ id: id del gemello }), usate dalla deduplica
if (body.fonte === 'DOPPIONI' && body.uguali && typeof body.uguali === 'object') {
  const uguali = {};
  for (const [a, b] of Object.entries(body.uguali).slice(0, 20000)) if (typeof b === 'string' && a.length <= 200 && b.length <= 200) uguali[a] = b;
  sd.uguali = uguali;
  return [{ json: { ok: true, salvati: Object.keys(uguali).length } }];
}
const albi = body.fonte === 'ALBI';
if (!['PICA', 'ALBI'].includes(body.fonte) || !Array.isArray(body.bandi)) return [{ json: { ok: false, errore: 'formato non valido' } }];
const S = (v, n) => typeof v === 'string' ? v.slice(0, n) : null;
const validi = body.bandi.slice(0, 5000).filter(b => b && typeof b.id === 'string' && b.id.startsWith(albi ? 'albo-' : 'pica-') && /^\\d{4}-\\d{2}-\\d{2}$/.test(b.scadenza) && typeof b.url === 'string' && b.url.startsWith(albi ? 'https://' : 'https://pica.cineca.it/'));
const pica = validi.map(b => ({ id: S(b.id, 200), fonte: albi ? S(b.fonte, 40) : 'PICA', titolo: S(b.titolo, 600), tipo: S(b.tipo, 60), ateneo: S(b.ateneo, 120), regione: S(b.regione, 40), dipartimento: S(b.dipartimento, 160), area: S(b.area, 120), ssd: Array.isArray(b.ssd) ? b.ssd.filter(x => typeof x === 'string').slice(0, 10).map(x => x.slice(0, 20)) : [], scadenza: b.scadenza, ora: S(b.ora, 5), pubblicato: S(b.pubblicato, 10), posti: Number.isFinite(b.posti) ? b.posti : null, referente: S(b.referente, 80), contatto: S(b.contatto, 120), descrizione: S(b.descrizione, 700), url: b.url, urlFonte: albi && typeof b.urlFonte === 'string' && b.urlFonte.startsWith('https://') ? b.urlFonte.slice(0, 500) : b.url }));
if (albi) {
  // albi che il server non legge (IP bloccato o albi Python): li mandano la VPS e il PC.
  // body.albi = slug letti bene in questo invio: si sostituiscono solo quelli, gli altri restano (VPS e PC non si cancellano a vicenda).
  const coperti = Array.isArray(body.albi) ? body.albi.filter(s => typeof s === 'string' && /^[a-z0-9-]{2,40}$/.test(s)).map(s => 'albo-' + s + '-') : null;
  const tieni = coperti ? (sd.albiLocali || []).filter(b => !coperti.some(p => b.id.startsWith(p)) && !pica.some(x => x.id === b.id)) : [];
  sd.albiLocali = [...tieni, ...pica];
  sd.albiAggiornato = new Date().toISOString();
  const falliti = Object.entries(sd.fonti || {}).filter(([k, v]) => k.startsWith('Albo ') && !v.ok).map(([k]) => 'albo-' + k.slice(5) + '-');
  const locale = p => falliti.includes(p) || !(sd.albiServer || []).includes(p);
  const daPC = pica.filter(b => falliti.some(p => b.id.startsWith(p)) || !(sd.albiServer || []).some(p => b.id.startsWith(p)));
  const vecchi = (coperti || []).filter(locale);
  sd.bandi = [...(sd.bandi || []).filter(b => !daPC.some(x => x.id === b.id) && !vecchi.some(p => b.id.startsWith(p))), ...daPC].sort((a, b) => a.scadenza.localeCompare(b.scadenza));
  return [{ json: { ok: true, ricevuti: body.bandi.length, salvati: daPC.length } }];
}
sd.pica = pica;
sd.picaAggiornato = new Date().toISOString();
sd.fonti = { ...(sd.fonti || {}), PICA: { ok: pica.length > 0, bandi: pica.length, ricevuto: sd.picaAggiornato } };
// shortcut: i PICA entrano subito nell'elenco, la deduplica con il MUR avviene al prossimo giro pianificato.
sd.bandi = [...(sd.bandi || []).filter(b => b.fonte !== 'PICA'), ...pica].sort((a, b) => a.scadenza.localeCompare(b.scadenza));
return [{ json: { ok: true, ricevuti: body.bandi.length, salvati: pica.length } }];`;

const auth = CRED ? { authentication: 'headerAuth' } : {};
const wh = (id, name, method, p, mode, pos, protetto) => ({
  id, name, type: 'n8n-nodes-base.webhook', typeVersion: 2, position: pos,
  parameters: { httpMethod: method, path: p, responseMode: mode, ...(protetto ? auth : {}), options: { allowedOrigins: '*' } },
  ...(protetto && CRED ? { credentials: CRED } : {}),
});
const code = (id, name, js, pos) => ({ id, name, type: 'n8n-nodes-base.code', typeVersion: 2, position: pos, parameters: { jsCode: js } });
const risposta = (id, name, pos, cache) => ({
  id, name, type: 'n8n-nodes-base.respondToWebhook', typeVersion: 1.1, position: pos,
  parameters: { respondWith: 'firstIncomingItem', options: { responseHeaders: { entries: [{ name: 'Access-Control-Allow-Origin', value: '*' }, { name: 'Cache-Control', value: cache }] } } },
});

const workflow = {
  name: 'JazzBando · raccogli e servi i bandi universitari',
  nodes: [
    { id: 'sched', name: 'Ogni giorno alle 10', type: 'n8n-nodes-base.scheduleTrigger', typeVersion: 1.2, position: [0, 0], parameters: { rule: { interval: [{ field: 'days', daysInterval: 1, triggerAtHour: 10, triggerAtMinute: 0 }] } } },
    wh('wh-agg', 'Webhook aggiorna', 'GET', 'jazzbando-aggiorna', 'onReceived', [0, 180], true),
    code('c-racc', 'Raccogli bandi', raccogliCode, [260, 80]),
    wh('wh-get', 'Webhook bandi', 'GET', 'jazzbando', 'responseNode', [0, 400], false),
    code('c-leggi', 'Leggi bandi attivi', leggiCode, [260, 400]),
    risposta('r-get', 'Rispondi bandi', [520, 400], 'public, max-age=300'),
    wh('wh-ing', 'Webhook ingest PICA', 'POST', 'jazzbando-ingest', 'responseNode', [0, 620], true),
    code('c-ing', 'Salva PICA', ingestCode, [260, 620]),
    risposta('r-ing', 'Rispondi ingest', [520, 620], 'no-store'),
  ],
  connections: {
    'Ogni giorno alle 10': { main: [[{ node: 'Raccogli bandi', type: 'main', index: 0 }]] },
    'Webhook aggiorna': { main: [[{ node: 'Raccogli bandi', type: 'main', index: 0 }]] },
    'Webhook bandi': { main: [[{ node: 'Leggi bandi attivi', type: 'main', index: 0 }]] },
    'Leggi bandi attivi': { main: [[{ node: 'Rispondi bandi', type: 'main', index: 0 }]] },
    'Webhook ingest PICA': { main: [[{ node: 'Salva PICA', type: 'main', index: 0 }]] },
    'Salva PICA': { main: [[{ node: 'Rispondi ingest', type: 'main', index: 0 }]] },
  },
  // Le risposte GET pesano ~1,5 MB: non salvare le esecuzioni riuscite, solo gli errori.
  settings: { executionOrder: 'v1', timezone: 'Europe/Rome', saveDataSuccessExecution: 'none', saveDataErrorExecution: 'all', saveManualExecutions: false },
};

const out = path.join(__dirname, 'workflow.json');
fs.writeFileSync(out, JSON.stringify(workflow, null, 2));
console.log('scritto', out, Math.round(fs.statSync(out).size / 1024) + ' KB');
