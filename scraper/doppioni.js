// Pulizia dei possibili doppioni tra fonti (core.candidati): stesso ateneo, scadenza e tipo, ma senza SSD per confrontarli.
// Apre i due bandi (pagina e primo PDF) e li dichiara uguali solo con una prova nel testo; altrimenti restano entrambi.
// Non cancella nulla: produce { id: id del gemello } che core.deduplica usa per unire. Esiti in scraper/.cache-doppioni.json.
const fs = require('fs');
const path = require('path');
const core = require('./core');
const { scarica, pdfTesto, linkPdf, testoHtml, ocrLocale } = require('./arricchisci');

global.window = global.window || {};
require('../data/riferimenti.js');
const RIF = window.JAZZBANDO_RIF;
const CACHE = path.join(__dirname, '.cache-doppioni.json');
const VERSIONE = 4; // regole di confronto: se cambiano, le coppie si riaprono
const TENTATIVI = 3; // pagina che non risponde: si riprova nei giri dopo, poi la coppia resta separata

const norm = u => String(u || '').replace(/^https?:\/\/(www\.)?/i, '').replace(/#.*$/, '').replace(/\/+(\?|$)/, '$1').toLowerCase();
const parole = s => core.decodifica(String(s || '')).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

// Testo e link di un bando: pagina + primo allegato PDF (le scansioni restano senza testo, niente OCR qui).
async function apri(b, UA) {
  const { buf, pdf } = await scarica(b.url, UA);
  if (pdf) return { testo: (await pdfTesto(buf)).testo, link: [norm(b.url)], pdf: norm(b.url) };
  const html = buf.toString('utf8');
  const link = [...html.matchAll(/href="([^"]+)"/gi)].map(m => { try { return norm(new URL(m[1].replace(/&amp;/g, '&'), b.url).href); } catch { return ''; } }).filter(Boolean);
  let testo = testoHtml(html);
  const l = linkPdf(html, b.url);
  if (l) { try { const a = await scarica(l, UA); if (a.pdf) testo += '\n' + (await pdfTesto(a.buf)).testo; } catch { /* allegato muto: resta la pagina */ } }
  return { testo, link: [norm(b.url), ...link], pdf: l ? norm(l) : null };
}

// Controllo nel dettaglio (una volta a settimana, solo sulle coppie rimaste incerte): pagina e fino a 5 allegati PDF,
// ognuno come documento a sé; le scansioni passano dall'OCR locale. Ogni documento di A si confronta con ogni documento di B.
async function apriTutto(b, UA) {
  const { buf, pdf } = await scarica(b.url, UA);
  const docs = [], scansioni = [];
  const leggiPdf = async x => { const t = await pdfTesto(x); if (t.scansione) scansioni.push(x); else docs.push(t.testo); };
  if (pdf) { await leggiPdf(buf); return { link: [norm(b.url)], docs, scansioni }; }
  const html = buf.toString('utf8');
  const hrefs = [...html.matchAll(/href="([^"]+)"/gi)].map(m => { try { return new URL(m[1].replace(/&amp;/g, '&'), b.url).href; } catch { return ''; } }).filter(Boolean);
  docs.push(testoHtml(html));
  const allegati = [...new Set(hrefs.filter(h => /\.pdf(\?|$)/i.test(h) || (/view=files|\/download|allegat/i.test(h) && !/\.(docx?|xlsx?|zip)(\?|$)/i.test(h))))].slice(0, 5);
  for (const l of allegati) { try { const a = await scarica(l, UA); if (a.pdf) await leggiPdf(a.buf); } catch { /* allegato muto */ } }
  return { link: [norm(b.url), ...hrefs.map(norm)], docs, scansioni };
}

function confrontaTutto(a, ta, b, tb, conta) {
  let diversi = null;
  for (const da of ta.docs) for (const db of tb.docs) {
    const r = confronta(a, { testo: da, link: ta.link }, b, { testo: db, link: tb.link }, conta);
    if (r.esito === 'uguali') return r;
    if (r.esito === 'diversi') diversi = r;
  }
  return diversi || { esito: 'incerto' };
}

const ssd = t => new Set(core.settori(t).filter(x => RIF.ssd[x] || RIF.vecchi[x]));
// codici propri di un bando: CUP, codici con trattini bassi (2026_IDR_DMEC_33), "codice concorso X"
const codici = t => new Set([...String(t).matchAll(/\bCUP\W{0,3}([A-Z]\d{2}[A-Z0-9]{12})\b|\b([A-Z0-9]{2,}(?:_[A-Z0-9]+){2,})\b|codice (?:concorso|bando|selezione|procedura)\W{0,3}([A-Z0-9][A-Z0-9/_.-]{2,20})/gi)].map(m => (m[1] || m[2] || m[3]).toUpperCase()));
// numero del decreto in testa al bando (non quelli citati nel resto, che si ripetono tra bandi dello stesso ateneo)
const decreti = t => new Set([...String(t).slice(0, 800).matchAll(/\b(?:D\.?\s?R\.?|D\.?\s?D\.?|D\.?\s?P\.?|decreto(?: rettorale| direttoriale)?|prot(?:ocollo)?\.?|rep(?:ertorio)?\.?)\s*(?:n\.?|nr\.?|num\.?|°)?\s*(\d{1,6}\s?\/\s?20\d\d)\b/gi)].map(m => m[1].replace(/\s/g, '')));
const comune = (a, b) => [...a].some(x => b.has(x));

// 'uguali' con il motivo, 'diversi' (SSD distinti) o 'incerto' (nessuna prova: restano entrambi).
// conta: quanti bandi usano ogni url (una pagina elenco condivisa da più bandi non prova nulla)
function confronta(a, ta, b, tb, conta = new Map()) {
  const [ua, ub] = [norm(a.url), norm(b.url)];
  // una pagina che rimanda a due o più bandi noti è un elenco (es. 'altri bandi' nel MUR): i suoi link non provano nulla
  const elenco = (t, proprio) => new Set(t.link.filter(u => u !== proprio && conta.has(u))).size >= 2;
  const link = ua === ub ? ((conta.get(ua) || 2) === 2 && ua) : [ub, ua].find((u, i) => (conta.get(u) || 1) === 1 && !elenco(i ? tb : ta, i ? ub : ua) && (i ? tb : ta).link.includes(u));
  if (link) return { esito: 'uguali', perche: 'link', prova: link };
  const [na, nb] = [parole(a.titolo), parole(b.titolo)];
  if (na.length >= 30 && nb.length >= 30 && (na.includes(nb) || nb.includes(na))) return { esito: 'uguali', perche: 'titolo' };
  const [sa, sb] = [ssd(ta.testo), ssd(tb.testo)];
  if (sa.size && sb.size) {
    if (sa.size === sb.size && [...sa].every(x => sb.has(x))) return { esito: 'uguali', perche: 'ssd' };
    if (!comune(sa, sb)) return { esito: 'diversi', perche: 'ssd' };
  }
  // codici e decreti valgono solo in testa al bando: più sotto si citano quelli di altri bandi
  const [ca, cb] = [codici(ta.testo.slice(0, 1500)), codici(tb.testo.slice(0, 1500))];
  const codice = ca.size <= 2 && cb.size <= 2 && [...ca].find(x => cb.has(x));
  if (codice) return { esito: 'uguali', perche: 'codice', prova: codice };
  const anno = +core.oggiRoma().slice(0, 4); // decreti di anni vecchi sono regolamenti citati, non il bando
  const decreto = [...decreti(ta.testo)].find(x => decreti(tb.testo).has(x) && +x.slice(-4) >= anno - 1);
  if (decreto) return { esito: 'uguali', perche: 'decreto', prova: decreto };
  return { esito: 'incerto' };
}

async function verifica(bandi, { UA, max = 800, paralleli = 4, dettaglio = false, maxDettaglio = 300 } = {}) {
  const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {};
  const chiave = (a, b) => [a.id, b.id].sort().join('|');
  const conta = new Map();
  for (const b of bandi) for (const u of [b.url, ...(b.altriLink || []).map(x => x.url)]) conta.set(norm(u), (conta.get(norm(u)) || 0) + 1);
  const coppie = core.candidati(bandi);
  const daFare = coppie.filter(([a, b]) => { const e = cache[chiave(a, b)]; return !e || e.v !== VERSIONE || (e.esito === 'errore' && (e.tentativi || 0) < TENTATIVI); });
  // ogni bando si apre una volta sola per giro, anche se sta in più coppie
  const testi = new Map();
  const daAprire = [...new Map(daFare.flat().map(b => [b.id, b])).values()].slice(0, max);
  for (let i = 0; i < daAprire.length; i += paralleli) {
    await Promise.all(daAprire.slice(i, i + paralleli).map(async b => { try { testi.set(b.id, await apri(b, UA)); } catch (e) { testi.set(b.id, { errore: String(e.message).slice(0, 80) }); } }));
  }
  for (const [a, b] of daFare) {
    const [ta, tb] = [testi.get(a.id), testi.get(b.id)];
    if (!ta || !tb) continue; // oltre il tetto del giro: al prossimo
    const k = chiave(a, b);
    cache[k] = ta.errore || tb.errore ? { esito: 'errore', tentativi: (cache[k]?.tentativi || 0) + 1, v: VERSIONE } : { ...confronta(a, ta, b, tb, conta), v: VERSIONE };
  }
  if (dettaglio) {
    const fermi = coppie.filter(([a, b]) => { const e = cache[chiave(a, b)]; return e && e.v === VERSIONE && e.d !== VERSIONE && (e.esito === 'incerto' || (e.esito === 'errore' && (e.tentativi || 0) >= TENTATIVI)); });
    const aperti = new Map();
    const lotto = [...new Map(fermi.flat().map(b => [b.id, b])).values()].slice(0, maxDettaglio);
    for (let i = 0; i < lotto.length; i += paralleli) {
      await Promise.all(lotto.slice(i, i + paralleli).map(async b => { try { aperti.set(b.id, await apriTutto(b, UA)); } catch (e) { aperti.set(b.id, { errore: String(e.message).slice(0, 80) }); } }));
    }
    const scansioni = [...aperti].flatMap(([id, t]) => (t.scansioni || []).map((buf, i) => ({ id: id + '#' + i, buf })));
    const letti = ocrLocale(scansioni);
    for (const [id, t] of aperti) for (let i = 0; i < (t.scansioni || []).length; i++) if (letti[id + '#' + i]) t.docs.push(letti[id + '#' + i]);
    const prima = {};
    for (const [a, b] of fermi) {
      const [ta, tb] = [aperti.get(a.id), aperti.get(b.id)];
      if (!ta || !tb) continue; // oltre il tetto: la settimana dopo
      const k = chiave(a, b);
      // ancora muto o ancora incerto: resta separato e non si riapre fino a nuove regole (VERSIONE)
      cache[k] = ta.errore || tb.errore ? { ...cache[k], d: VERSIONE } : { ...confrontaTutto(a, ta, b, tb, conta), v: VERSIONE, d: VERSIONE };
      prima[cache[k].esito] = (prima[cache[k].esito] || 0) + 1;
    }
    console.log('doppioni, controllo nel dettaglio:', fermi.length, 'coppie ferme,', lotto.length, 'bandi aperti,', scansioni.length, 'scansioni in OCR, esiti', JSON.stringify(prima));
  }
  // via le coppie di bandi scaduti
  const vivi = new Set(bandi.map(b => b.id));
  for (const k of Object.keys(cache)) if (!k.split('|').every(id => vivi.has(id))) delete cache[k];
  fs.writeFileSync(CACHE, JSON.stringify(cache));
  // uno a uno: le prove più forti prima, ogni bando si unisce a un solo gemello
  const forza = { link: 0, titolo: 1, codice: 2, decreto: 3, ssd: 4 };
  const uguali = {};
  for (const [a, b] of coppie.map(([a, b]) => [a, b, cache[chiave(a, b)]]).filter(x => x[2]?.esito === 'uguali').sort((x, y) => forza[x[2].perche] - forza[y[2].perche])) {
    if (uguali[a.id] || uguali[b.id]) continue;
    uguali[a.id] = b.id; uguali[b.id] = a.id;
  }
  const esiti = {};
  for (const [a, b] of coppie) { const e = cache[chiave(a, b)]?.esito || 'da fare'; esiti[e] = (esiti[e] || 0) + 1; }
  console.log('doppioni:', coppie.length, 'coppie da verificare', JSON.stringify(esiti), 'unite', Object.keys(uguali).length / 2);
  return uguali;
}

module.exports = { verifica, confronta, confrontaTutto };
