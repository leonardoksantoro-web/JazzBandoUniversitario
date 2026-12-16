// Legge il bando (pagina e PDF) quando la scheda non basta: tipo "Altro" o nessun settore (SSD).
// Ricava tipo, settori, dipartimento e area dal testo. Il PDF si legge in memoria con anydoc e non si archivia.
// PDF scansionati: OCR con Firecrawl Parse (anydoc, ocr 'hosted') finché ci sono crediti (FIRECRAWL_API_KEY), poi RapidOCR locale via uv.
// I risultati restano in scraper/.cache-pdf.json: ogni bando si legge una volta sola.
const fs = require('fs');
const path = require('path');
const core = require('./core');

global.window = global.window || {};
require('../data/riferimenti.js');
const RIF = window.JAZZBANDO_RIF;
const noto = x => RIF.ssd[x] || RIF.vecchi[x];

const CACHE = path.join(__dirname, '.cache-pdf.json');
const anydoc = require('@firecrawl/anydoc');

// PDF in memoria con anydoc (skill convert-documents-to-markdown di Firecrawl): niente file su disco.
// Pagine scansionate: anydoc rifiuta con code 'needsOcr', e il PDF torna per l'OCR.
async function pdfTesto(buf) {
  try { return { testo: await anydoc.toMarkdownBytes(buf) }; }
  catch (e) { if (e.code === 'needsOcr') return { testo: '', scansione: true }; throw e; }
}

const testoHtml = h => core.decodifica(String(h).replace(/<(script|style)[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ');
// Primo allegato che sembra il bando: PDF diretto, viewer Titulus o link "download/allegato"
function linkPdf(html, base) {
  const hrefs = [...String(html).matchAll(/href="([^"]+)"/gi)].map(m => m[1].replace(/&amp;/g, '&'));
  const h = hrefs.find(x => /\.pdf(\?|$)/i.test(x)) || hrefs.find(x => /view=files|\/download|allegat/i.test(x) && !/\.(docx?|xlsx?|zip)(\?|$)/i.test(x));
  if (!h) return null;
  try { return new URL(h, base).href; } catch { return null; }
}

async function scarica(url, UA) {
  const r = await fetch(url, { headers: UA, signal: AbortSignal.timeout(45000) });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  const buf = Buffer.from(await r.arrayBuffer());
  const pdf = /pdf/i.test(r.headers.get('content-type') || '') || buf.subarray(0, 5).toString() === '%PDF-';
  return { buf, pdf };
}

// Testo del bando: pagina + primo PDF. Se il PDF non ha testo, lo restituisce per l'OCR.
async function leggi(b, UA) {
  const { buf, pdf } = await scarica(b.url, UA);
  if (pdf) { const t = await pdfTesto(buf); return t.scansione ? { testo: '', scansione: buf } : t; }
  const html = buf.toString('utf8');
  let testo = testoHtml(html);
  const l = linkPdf(html, b.url);
  if (l) {
    try {
      const a = await scarica(l, UA);
      if (a.pdf) { const t = await pdfTesto(a.buf); if (t.scansione) return { testo, scansione: a.buf }; testo += '\n' + t.testo; }
    } catch { /* l'allegato non risponde: resta il testo della pagina */ }
  }
  return { testo };
}

function estrai(b, testo) {
  const testa = testo.slice(0, 3000);
  const t = b.tipo === 'Altro' ? core.tipo(testa) : null;
  const ssd = core.settori(testo).filter(noto).slice(0, 4);
  return {
    tipo: t && t !== 'Altro' ? t : null,
    ssd,
    dipartimento: b.dipartimento ? null : (d => d && !/^scuola di dottorato/i.test(d) ? core.pulisciNome(d) : null)(core.dipartimento(testa)),
    area: b.area ? null : core.area(testa, ssd),
    caratteri: testo.length,
  };
}

// OCR locale (lento, gratis, offline): RapidOCR via uv sulle prime 3 pagine, un solo lotto per giro.
const OCR_PY = `
import sys, json, base64, pymupdf
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
for riga in sys.stdin:
    j = json.loads(riga)
    testo = []
    try:
        doc = pymupdf.open(stream=base64.b64decode(j["pdf"]), filetype="pdf")
        for p in doc.pages(0, min(3, doc.page_count)):
            res, _ = ocr(p.get_pixmap(dpi=150).tobytes("png"))
            testo += [r[1] for r in (res or [])]
    except Exception:
        testo = []
    print(json.dumps({"id": j["id"], "testo": "\\n".join(testo)}), flush=True)
`;
function ocrLocale(lotto) {
  if (!lotto.length) return {};
  const input = lotto.map(x => JSON.stringify({ id: x.id, pdf: x.buf.toString('base64') })).join('\n') + '\n';
  const r = require('child_process').spawnSync('uv', ['run', '--no-project', '--quiet', '--with', 'pymupdf', '--with', 'rapidocr-onnxruntime', 'python', '-c', OCR_PY], { input, maxBuffer: 200e6, timeout: 90 * 60000 });
  if (r.error || r.status !== 0) { console.error('OCR locale non riuscito:', (r.error?.message || r.stderr?.toString() || '').slice(0, 300)); return {}; }
  const out = {};
  for (const riga of r.stdout.toString('utf8').split('\n')) if (riga.trim()) { try { const j = JSON.parse(riga); if (j.testo) out[j.id] = j.testo; } catch { /* avvisi di python */ } }
  return out;
}

// Crediti Firecrawl rimasti: senza chiave o senza risposta si passa all'OCR locale.
async function creditiFirecrawl() {
  const k = process.env.FIRECRAWL_API_KEY;
  if (!k) return 0;
  try {
    const r = await fetch('https://api.firecrawl.dev/v2/team/credit-usage', { headers: { Authorization: 'Bearer ' + k }, signal: AbortSignal.timeout(15000) });
    const j = await r.json();
    return Number(j?.data?.remainingCredits ?? j?.data?.remaining_credits ?? 0);
  } catch { return 0; }
}

// OCR: prima Firecrawl Parse (veloce) finché ci sono crediti, poi RapidOCR locale per il resto.
async function ocr(lotto) {
  const out = {};
  let firecrawl = (await creditiFirecrawl()) > 0;
  console.log('OCR: crediti Firecrawl ' + (firecrawl ? 'disponibili' : 'finiti o assenti, uso l\'OCR locale'));
  for (let i = 0, attese = 0; firecrawl && i < lotto.length; i++) {
    const x = lotto[i];
    try { out[x.id] = await anydoc.toMarkdownBytes(x.buf, null, { ocr: 'hosted' }); }
    catch (e) {
      // limite al minuto del piano gratuito (10 richieste): aspetta e riprova lo stesso PDF
      if (/req\/min/i.test(e.message) && attese++ < 20) { await new Promise(r => setTimeout(r, 61000)); i--; continue; }
      console.error('OCR Firecrawl non riuscito', x.id, e.code, String(e.message).slice(0, 120));
      if (/limit|credits/i.test(e.message)) firecrawl = false; // crediti finiti: il resto va all'OCR locale
    }
  }
  return { ...out, ...ocrLocale(lotto.filter(x => !(x.id in out))) };
}

async function arricchisci(bandi, { UA, max = 300, paralleli = 4 } = {}) {
  const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {};
  const daFare = bandi.filter(b => (b.tipo === 'Altro' || !(b.ssd || []).length) && !(b.id in cache)).slice(0, max);
  const scansioni = [];
  let letti = 0, errori = 0;
  for (let i = 0; i < daFare.length; i += paralleli) {
    await Promise.all(daFare.slice(i, i + paralleli).map(async b => {
      try {
        const r = await leggi(b, UA);
        if (r.scansione) scansioni.push({ id: b.id, b, buf: r.scansione, testo: r.testo });
        else { cache[b.id] = estrai(b, r.testo); letti++; }
      } catch (e) { cache[b.id] = { errore: String(e.message).slice(0, 80) }; errori++; }
    }));
  }
  const testi = await ocr(scansioni.slice(0, 60)); // shortcut: max 60 OCR per giro per stare nei limiti gratuiti, gli altri al giro dopo
  for (const s of scansioni) if (s.id in testi) cache[s.id] = { ...estrai(s.b, s.testo + '\n' + testi[s.id]), ocr: true };
  fs.writeFileSync(CACHE, JSON.stringify(cache));
  console.log(`letti ${letti} bandi, ${Object.keys(testi).length} con OCR, ${errori} errori, da fare ancora ${bandi.filter(b => (b.tipo === 'Altro' || !(b.ssd || []).length) && !(b.id in cache)).length}`);
  return cache;
}

// Completa i bandi con quanto letto: non sovrascrive mai un dato già presente nella fonte.
function applica(bandi, cache) {
  for (const b of bandi) {
    const e = cache[b.id];
    if (!e || e.errore) continue;
    if (b.tipo === 'Altro' && e.tipo) b.tipo = e.tipo;
    if (!(b.ssd || []).length && e.ssd?.length) b.ssd = e.ssd;
    if (!b.dipartimento && e.dipartimento) b.dipartimento = e.dipartimento;
    if (!b.area && e.area) b.area = e.area;
  }
  return bandi;
}

module.exports = { arricchisci, applica, linkPdf, estrai, creditiFirecrawl, scarica, pdfTesto, testoHtml, ocrLocale };
