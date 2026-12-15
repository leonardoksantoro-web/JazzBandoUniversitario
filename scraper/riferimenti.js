// Elenchi di riferimento per i filtri: node scraper/riferimenti.js
// Settori 2024 (GSD e SSD) dal MUR, dipartimenti degli atenei statali da IndicePA (open data CC BY 4.0).
// Cambiano di rado: si rilancia a mano, non serve nel workflow n8n.
const fs = require('fs');
const path = require('path');
const { ateneo, AREE } = require('./core');

const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) JazzBandoUniversitario', 'Accept-Language': 'it-IT' };
const testo = async url => { const r = await fetch(url, { headers: UA, signal: AbortSignal.timeout(60000) }); if (!r.ok) throw new Error(`HTTP ${r.status} su ${url}`); return r.text(); };
const pulisci = s => s.replace(/<[^>]*>/g, '').replace(/&#039;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();

// Righe <td>codice</td><td>nome</td> delle tabelle di cercauniversita.mur.gov.it
function righe(html, re) {
  const out = {};
  for (const m of html.matchAll(/<td[^>]*>\s*([^<]+?)\s*<\/td>\s*<td[^>]*>([\s\S]*?)<\/td>/g)) if (re.test(m[1])) out[m[1]] = pulisci(m[2]);
  return out;
}

// "LOGICA MATEMATICA, DIDATTICA..." → "Logica matematica, didattica..."
const frase = s => s === s.toUpperCase() ? s.charAt(0) + s.slice(1).toLowerCase() : s;

// "DABC - Dipartimento di Architettura..." → "Dipartimento di Architettura..."; tiene solo i dipartimenti veri
const ACCENTI = { a: 'à', e: 'è', i: 'ì', o: 'ò', u: 'ù' };
function nomeDipartimento(s) {
  let t = pulisci(s).replace(/^[A-Z0-9]{2,10}\s*[-–]\s*/, '')
    .replace(/\s+[-–]\s+.*$/, '')            // "... - Fatturazione elettronica", "... - DAFNAE"
    .replace(/\s*\([^)]*\)\s*$/, '')          // "... (DAR)"
    .replace(/([aeiou])'(?=[\s,.]|$)/gi, (_, v) => ACCENTI[v.toLowerCase()] || v); // "Societa'" → "Società"
  if (!/^dipartimento\b/i.test(t) || /interdipartimental|amministrativ|affari generali|ufficio|segreteria|fatturazione|contabilit/i.test(t)) return null;
  t = frase(t).replace(/^dipartimento/, 'Dipartimento');
  return /^Dipartimento \S+$/.test(t) ? null : t; // solo sigla ("Dipartimento DICEAM"): scartato
}

async function dipartimentiIPA() {
  const sql = `SELECT e."Denominazione_ente" AS ente, u."Descrizione_uo" AS uo FROM "b0aa1f6c-f135-4c8a-b416-396fed4e1a5d" u JOIN "d09adf99-dc10-4349-8c53-27b1e5aa97b6" e ON e."Codice_IPA"=u."Codice_IPA" WHERE e."Codice_Categoria"='L17' AND u."Descrizione_uo" ILIKE '%dipartiment%'`;
  const r = JSON.parse(await testo('https://indicepa.gov.it/ipa-dati/api/3/action/datastore_search_sql?sql=' + encodeURIComponent(sql)));
  const out = {};
  for (const { ente, uo } of r.result.records) {
    const d = nomeDipartimento(uo);
    if (!d) continue;
    const a = ateneo(ente.replace(/'/g, 'à')).ateneo; // IPA scrive "Universita'"
    const m = (out[a] ||= new Map()); const k = d.toLowerCase().replace(/[^a-zàèéìòù]/g, ''); if (!m.has(k)) m.set(k, d);
  }
  return Object.fromEntries(Object.entries(out).sort().map(([a, s]) => [a, [...s.values()].sort((x, y) => x.localeCompare(y, 'it'))]));
}

(async () => {
  const gsd = righe(await testo('https://cercauniversita.mur.gov.it/gsd-2024/docenti'), /^\d{2}\/[A-Z]{4}-\d{2}$/);
  const ssd = righe(await testo('https://cercauniversita.mur.gov.it/ssd-2024/docenti'), /^[A-Z]{4}-\d{2}\/[A-Z]$/);
  for (const k in gsd) gsd[k] = frase(gsd[k]);
  const dipartimenti = await dipartimentiIPA();
  // Vecchi SSD (es. SECS-P/01) → nuovi del DM 639/2024: tabella fissa, vedi ssd-2015-2024.json
  const { vecchi } = require('./ssd-2015-2024.json');
  const out = { aggiornato: new Date().toISOString().slice(0, 10), aree: AREE, gsd, ssd, vecchi, dipartimenti };
  if (Object.keys(gsd).length < 150 || Object.keys(ssd).length < 300) throw new Error('elenchi MUR troppo corti: pagina cambiata?');
  fs.writeFileSync(path.join(__dirname, '..', 'data', 'riferimenti.js'), 'window.JAZZBANDO_RIF=' + JSON.stringify(out) + ';\n');
  console.log('GSD', Object.keys(gsd).length, 'SSD', Object.keys(ssd).length, 'atenei con dipartimenti', Object.keys(dipartimenti).length, 'dipartimenti', Object.values(dipartimenti).flat().length);
})().catch(e => { console.error(e.message); process.exit(1); });
