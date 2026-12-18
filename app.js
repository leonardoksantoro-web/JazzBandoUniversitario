// JazzBandoUniversitario · interfaccia. Nessuna dipendenza.
// Dati: webhook n8n (sempre aggiornato); se non risponde, la copia locale data/bandi.js.
const FONTE_LIVE = 'https://n8n.srv1645737.hstgr.cloud/webhook/jazzbando';
const REGIONI = ['Piemonte', "Valle d'Aosta", 'Lombardia', 'Trentino-Alto Adige', 'Veneto', 'Friuli-Venezia Giulia', 'Liguria', 'Emilia-Romagna', 'Toscana', 'Umbria', 'Marche', 'Lazio', 'Abruzzo', 'Molise', 'Campania', 'Puglia', 'Basilicata', 'Calabria', 'Sicilia', 'Sardegna'];
const ENTI = 'Enti di ricerca e AFAM';
const FAMIGLIE = [
  ['Dottorato', ['Dottorato']],
  ['Ricerca', ['Post-doc', 'Contratto di ricerca', 'Incarico di ricerca', 'Assegno di ricerca', 'Borsa di ricerca']],
  ['Ruolo', ['Ricercatore (RTT/RTD)', 'Professore', 'Tecnologo']],
  ['Didattica', ['Docenza a contratto', 'Didattica integrativa', 'Tutorato']],
  ['Altri', ['Collaborazione', 'Personale tecnico-amministrativo', 'Tirocinio', 'Ammissione a corsi', 'Premi e mobilità per studenti', 'Altro']],
];
const PASSO = 50;
// Spostamenti (px della mappa) dove il centro del riquadro cade fuori dalla regione.
const CENTRI = { Campania: [-8, 6], Puglia: [10, -12], Calabria: [6, 10], Lazio: [-6, 0], Liguria: [0, -10], Toscana: [-6, 0], Friuli: [0, 0], 'Emilia-Romagna': [0, -4], Sicilia: [8, 6], Marche: [4, 0] };

const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const linkSicuro = u => /^https?:\/\//i.test(u || '') ? u : null;
const oggi = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(new Date());
const giorni = d => Math.round((Date.parse(d) - Date.parse(oggi)) / 86400000);
const dataIt = d => d ? d.split('-').reverse().join('/') : '';
const numero = n => n.toLocaleString('it-IT');
const ICONE = {
  esterno: '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
  chiudi: '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  x: '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true" style="width:.9em;height:.9em"><path d="M6 6l12 12M18 6L6 18"/></svg>',
};

let BANDI = [];
const stato = { q: '', tipi: new Set(), regione: '', ateneo: '', area: '', dip: '', gsd: '', ssd: '', ordine: 'scadenza', mostra: PASSO, aperto: '' };
const FILTRI = ['regione', 'ateneo', 'dip', 'area', 'gsd', 'ssd'];

// Elenchi ufficiali (data/riferimenti.js): settori 2024 dal MUR, dipartimenti degli atenei statali da IndicePA.
const RIF = window.JAZZBANDO_RIF || { aree: {}, gsd: {}, ssd: {}, vecchi: {}, dipartimenti: {} };
const GSD_DA_SSD = Object.fromEntries(Object.keys(RIF.gsd).map(g => [g.slice(3), g])); // "IINF-05" → "09/IINF-05"
const areaDiGsd = g => RIF.aree[+g.slice(0, 2)] || '';
const VUOTE = ['di', 'del', 'della', 'dell', 'delle', 'dei', 'degli', 'ed', 'per', 'con', 'dipartimento'];
const paroleDip = s => norm(s).split(/[^a-z0-9]+/).filter(w => w.length > 1 && !VUOTE.includes(w));
// Un bando è del dipartimento scelto se ne contiene il nome o tutte le sue parole significative.
function dipCombacia(b, scelto) {
  if (!b.dipartimento) return false;
  if (norm(b.dipartimento).includes(norm(scelto))) return true;
  const p = paroleDip(scelto);
  return p.length > 0 && p.every(w => b._dipP.has(w));
}

// ---------- Dati ----------
// Prima la copia locale (subito a schermo), poi i dati live di n8n la sostituiscono.
async function caricaLive() {
  const r = await fetch(FONTE_LIVE, { signal: AbortSignal.timeout(15000) });
  if (!r.ok) throw new Error(r.status);
  const j = await r.json();
  if (!Array.isArray(j.bandi) || !j.bandi.length) throw new Error('vuoto');
  return j;
}

function prepara(lista) {
  return lista
    .filter(b => b.scadenza && b.scadenza >= oggi) // gli scaduti non si mostrano mai
    .map(b => {
      const gsd = new Set((`${b.titolo} ${b.descrizione || ''}`.match(/\b\d{2}\/[A-Z]{4}-\d{2}\b/g) || []).filter(g => RIF.gsd[g]));
      // settori vecchi (es. SECS-P/01) tradotti nei nuovi: così il bando compare nei filtri GSD e SSD
      const _ssd = [...new Set((b.ssd || []).flatMap(x => RIF.vecchi?.[x] || [x]))];
      for (const x of _ssd) if (GSD_DA_SSD[x.slice(0, 7)]) gsd.add(GSD_DA_SSD[x.slice(0, 7)]);
      const _gsd = [...gsd];
      const area = b.area || (_gsd.length ? areaDiGsd(_gsd[0]) : null);
      const nomi = [..._gsd.map(g => RIF.gsd[g]), ..._ssd.map(x => RIF.ssd[x] || '')];
      return { ...b, regione: b.regione || ENTI, area, _gsd, _ssd, _dipP: new Set(paroleDip(b.dipartimento)),
        _t: norm([b.titolo, b.ateneo, b.dipartimento, area, b.tipo, b.referente, (b.ssd || []).join(' '), _ssd.join(' '), _gsd.join(' '), nomi.join(' '), b.descrizione].join(' ')) };
    });
}

// ---------- Stato nell'indirizzo (link condivisibili) ----------
function leggiHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  stato.q = p.get('q') || '';
  stato.tipi = new Set((p.get('tipo') || '').split('|').filter(Boolean));
  stato.regione = p.get('regione') || '';
  stato.ateneo = p.get('ateneo') || '';
  stato.area = p.get('area') || '';
  stato.dip = p.get('dip') || '';
  stato.gsd = p.get('gsd') || '';
  stato.ssd = p.get('ssd') || '';
  stato.ordine = p.get('ordine') || 'scadenza';
  stato.aperto = p.get('bando') || '';
}
function scriviHash() {
  const p = new URLSearchParams();
  if (stato.q) p.set('q', stato.q);
  if (stato.tipi.size) p.set('tipo', [...stato.tipi].join('|'));
  for (const k of FILTRI) if (stato[k]) p.set(k, stato[k]);
  if (stato.ordine !== 'scadenza') p.set('ordine', stato.ordine);
  if (stato.aperto) p.set('bando', stato.aperto);
  history.replaceState(null, '', p.toString() ? '#' + p : location.pathname + location.search);
}

// ---------- Filtri ----------
function passa(b, salta) {
  if (salta !== 'q' && stato.q) { const parole = norm(stato.q).split(/\s+/).filter(Boolean); if (!parole.every(w => b._t.includes(w))) return false; }
  if (salta !== 'tipi' && stato.tipi.size && !stato.tipi.has(b.tipo)) return false;
  if (salta !== 'regione' && stato.regione && b.regione !== stato.regione) return false;
  if (salta !== 'ateneo' && stato.ateneo && b.ateneo !== stato.ateneo) return false;
  if (salta !== 'area' && stato.area && b.area !== stato.area) return false;
  if (salta !== 'dip' && stato.dip && !dipCombacia(b, stato.dip)) return false;
  if (salta !== 'gsd' && stato.gsd && !b._gsd.includes(stato.gsd)) return false;
  if (salta !== 'ssd' && stato.ssd && !b._ssd.includes(stato.ssd)) return false;
  return true;
}
const conta = (lista, k) => lista.reduce((m, b) => m.set(b[k], (m.get(b[k]) || 0) + 1), new Map());

// ---------- Disegno ----------
function disegnaChip() {
  const n = conta(BANDI.filter(b => passa(b, 'tipi')), 'tipo');
  $('#famiglie').innerHTML = FAMIGLIE.map(([fam, tipi]) => `
    <div class="famiglia" role="group" aria-label="${esc(fam)}"><span class="famiglia-nome">${esc(fam)}</span>
    ${tipi.map(t => { const c = n.get(t) || 0; const on = stato.tipi.has(t); return `<button type="button" class="chip" data-tipo="${esc(t)}" aria-pressed="${on}" ${!c && !on ? 'disabled' : ''}>${esc(t)} <span class="n">${numero(c)}</span></button>`; }).join('')}
    </div>`).join('');
}

function opzioni(sel, valori, attuale, vuoto) {
  sel.innerHTML = `<option value="">${esc(vuoto)}</option>` + valori.map(([v, c, testo = v]) => `<option value="${esc(v)}" ${c ? '' : 'class="zero"'} ${v === attuale ? 'selected' : ''}>${esc(testo)} (${numero(c)})</option>`).join('');
}

// ---------- Menu con ricerca (combobox ARIA) ----------
const COMBO = {};
const mostrato = k => !stato[k] ? '' : k === 'gsd' ? `${stato.gsd} ${RIF.gsd[stato.gsd] || ''}` : k === 'ssd' ? `${stato.ssd} ${RIF.ssd[stato.ssd] || ''}` : stato[k];
const alfabetico = (a, b) => a.localeCompare(b, 'it');

function creaCombo(k, libero) {
  const box = document.querySelector(`[data-combo="${k}"]`);
  const input = box.querySelector('input'), lista = box.querySelector('[role=listbox]');
  const c = COMBO[k] = { input, opzioni: [], visibili: [], attivo: -1 };
  const segna = () => {
    lista.querySelectorAll('[role=option]').forEach((li, i) => li.classList.toggle('attiva', i === c.attivo));
    const li = lista.querySelector('.attiva');
    if (li) { input.setAttribute('aria-activedescendant', li.id); li.scrollIntoView({ block: 'nearest' }); } else input.removeAttribute('aria-activedescendant');
  };
  const apriLista = tutte => {
    const q = tutte ? '' : norm(input.value).trim();
    c.visibili = c.opzioni.filter(o => !q || o._n.includes(q)).slice(0, 400);
    c.attivo = -1;
    lista.innerHTML = c.visibili.length
      ? c.visibili.map((o, i) => `<li role="option" id="o-${k}-${i}" data-i="${i}" class="${o.n ? '' : 'zero'}" aria-selected="${o.v === stato[k]}"><span>${esc(o.testo)}</span><span class="n">${numero(o.n)}</span></li>`).join('')
      : `<li class="nessuna">${libero ? 'Nessuna voce in elenco: premi Invio per cercare questo testo.' : 'Nessuna voce: prova un\u2019altra parola.'}</li>`;
    lista.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    segna();
  };
  const chiudiLista = () => { lista.hidden = true; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); };
  const scegli = v => {
    chiudiLista();
    filtra(() => {
      stato[k] = v;
      if (k === 'ateneo') stato.dip = '';
      if (k === 'gsd' && v && stato.ssd && !stato.ssd.startsWith(v.slice(3))) stato.ssd = '';
      if (k === 'ssd' && v && GSD_DA_SSD[v.slice(0, 7)]) stato.gsd = GSD_DA_SSD[v.slice(0, 7)];
    });
    input.value = mostrato(k);
  };
  input.addEventListener('focus', () => { input.select(); apriLista(true); });
  input.addEventListener('input', () => apriLista(false));
  input.addEventListener('blur', () => { chiudiLista(); if (!input.value.trim() && stato[k]) scegli(''); else input.value = mostrato(k); });
  input.addEventListener('keydown', e => {
    const n = c.visibili.length;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (lista.hidden) apriLista(true);
      if (n) { c.attivo = (c.attivo + (e.key === 'ArrowDown' ? 1 : -1) + n) % n; segna(); }
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const t = input.value.trim();
      if (c.attivo >= 0) scegli(c.visibili[c.attivo].v);
      else if (!t) scegli('');
      else if (n === 1) scegli(c.visibili[0].v);
      else if (libero) scegli(t);
      else if (n) { c.attivo = 0; segna(); }
    } else if (e.key === 'Escape' && !lista.hidden) {
      e.stopPropagation();
      chiudiLista();
      input.value = mostrato(k);
    }
  });
  lista.addEventListener('mousedown', e => { const li = e.target.closest('[data-i]'); if (li) { e.preventDefault(); scegli(c.visibili[+li.dataset.i].v); } });
  box.querySelector('.combo-apri').addEventListener('mousedown', e => { e.preventDefault(); if (lista.hidden) { input.focus(); apriLista(true); } else chiudiLista(); });
}

function riempiCombo(k, opzioni) {
  const c = COMBO[k];
  c.opzioni = opzioni.map(o => ({ ...o, _n: norm(o.v + ' ' + o.testo) }));
  if (document.activeElement !== c.input) c.input.value = mostrato(k);
}

function disegnaSelettori() {
  const reg = conta(BANDI.filter(b => passa(b, 'regione')), 'regione');
  opzioni($('#f-regione'), [...REGIONI, ENTI].filter(r => reg.get(r) || r === stato.regione).map(r => [r, reg.get(r) || 0]), stato.regione, 'Tutta Italia');
  // Atenei: quelli con bandi e quelli noti (a zero, più chiari)
  const at = conta(BANDI.filter(b => passa(b, 'ateneo')), 'ateneo');
  const atenei = new Set([...BANDI.map(b => b.ateneo), ...Object.keys(RIF.dipartimenti)]);
  riempiCombo('ateneo', [...atenei].sort(alfabetico).map(a => ({ v: a, testo: a, n: at.get(a) || 0 })));

  // Dipartimenti: con un ateneo scelto, l'elenco ufficiale più quelli trovati nei bandi
  const baseDip = BANDI.filter(b => passa(b, 'dip'));
  let dip;
  if (stato.ateneo) {
    // stesso nome scritto con virgolette o maiuscole diverse = una voce sola (vince l'elenco ufficiale)
    const nomi = new Map();
    for (const d of [...(RIF.dipartimenti[stato.ateneo] || []), ...baseDip.map(b => b.dipartimento).filter(Boolean)]) { const k = norm(d).replace(/[^a-z0-9]/g, ''); if (!nomi.has(k)) nomi.set(k, d); }
    dip = [...nomi.values()].sort(alfabetico).map(d => ({ v: d, testo: d, n: baseDip.filter(b => dipCombacia(b, d)).length }));
  } else {
    const n = conta(baseDip.filter(b => b.dipartimento), 'dipartimento');
    dip = [...n].sort((a, b) => alfabetico(a[0], b[0])).map(([d, c]) => ({ v: d, testo: d, n: c }));
  }
  riempiCombo('dip', dip);
  $('#n-dip').textContent = stato.ateneo
    ? (RIF.dipartimenti[stato.ateneo] ? 'Elenco ufficiale IndicePA più i dipartimenti citati nei bandi.' : 'Elenco dai bandi: per questo ateneo non c\u2019è un elenco ufficiale.')
    : 'Scegli un ateneo per vedere tutti i suoi dipartimenti.';

  // Aree: tutte le 14 aree CUN, anche a zero
  const ar = conta(BANDI.filter(b => passa(b, 'area') && b.area), 'area');
  opzioni($('#f-area'), Object.entries(RIF.aree).map(([i, a]) => [a, ar.get(a) || 0, `${String(i).padStart(2, '0')} ${a}`]), stato.area, 'Tutte le aree');

  // Settori concorsuali (GSD) e scientifici (SSD) 2024, ristretti all'area o al GSD scelti
  const g = new Map();
  for (const b of BANDI) if (passa(b, 'gsd')) for (const x of b._gsd) g.set(x, (g.get(x) || 0) + 1);
  riempiCombo('gsd', Object.entries(RIF.gsd).filter(([k]) => !stato.area || areaDiGsd(k) === stato.area).map(([k, nome]) => ({ v: k, testo: `${k} ${nome}`, n: g.get(k) || 0 })));
  const s = new Map();
  for (const b of BANDI) if (passa(b, 'ssd')) for (const x of b._ssd) s.set(x, (s.get(x) || 0) + 1);
  riempiCombo('ssd', Object.entries(RIF.ssd)
    .filter(([k]) => stato.gsd ? k.startsWith(stato.gsd.slice(3)) : !stato.area || areaDiGsd(GSD_DA_SSD[k.slice(0, 7)] || '') === stato.area)
    .map(([k, nome]) => ({ v: k, testo: `${k} ${nome}`, n: s.get(k) || 0 })));
  $('#ordine').value = stato.ordine;
  $('#q').value = stato.q;
}

function disegnaMappa() {
  const n = conta(BANDI.filter(b => passa(b, 'regione')), 'regione');
  const max = Math.max(1, ...REGIONI.map(r => n.get(r) || 0));
  REGIONI.forEach((r, i) => {
    const p = document.getElementById('r' + (i + 1));
    if (!p) return;
    const c = n.get(r) || 0;
    p.dataset.l = c ? Math.max(1, Math.ceil(5 * Math.sqrt(c / max))) : 0;
    p.classList.toggle('scelta', stato.regione === r);
    p.setAttribute('aria-pressed', stato.regione === r);
    p.setAttribute('aria-label', `${r}: ${numero(c)} bandi`);
    p.querySelector('title').textContent = `${r}: ${numero(c)} bandi`;
    let t = document.getElementById('c' + (i + 1));
    if (!t) { const bb = p.getBBox(); t = document.createElementNS('http://www.w3.org/2000/svg', 'text'); t.id = 'c' + (i + 1); t.setAttribute('class', 'conta'); t.setAttribute('aria-hidden', 'true'); t.setAttribute('x', bb.x + bb.width / 2 + (CENTRI[r]?.[0] || 0)); t.setAttribute('y', bb.y + bb.height / 2 + 5 + (CENTRI[r]?.[1] || 0)); p.parentNode.append(t); }
    t.textContent = c ? numero(c) : '';
    t.dataset.l = p.dataset.l;
  });
  const e = n.get(ENTI) || 0;
  $('#enti').innerHTML = e ? `<button type="button" class="chip" data-regione="${esc(ENTI)}" aria-pressed="${stato.regione === ENTI}">${ENTI} <span class="n">${numero(e)}</span></button>` : '';
}

function timbro(b) {
  const g = giorni(b.scadenza);
  const testo = g === 0 ? '<b>oggi</b>' : g === 1 ? '<b>1</b><small>giorno</small>' : `<b>${g}</b><small>giorni</small>`;
  return `<span class="timbro${g <= 7 ? ' urgente' : ''}" aria-hidden="true">${testo}<small class="data">${dataIt(b.scadenza).slice(0, 5)}</small></span>`;
}
// il numero di scheda solo quando è corto e leggibile (gli id degli albi sono indirizzi interi)
const protocollo = b => { const n = String(b.id).replace(/^(mur-[a-z]+|pica|bu)-/, ''); return `<b>${esc(b.fonte)}</b>` + (b.id.startsWith('albo-') || n.length > 24 ? '' : `, scheda ${esc(n)}`); };
// Evidenzia le parole cercate ignorando maiuscole e accenti (stessa norm della ricerca).
function evidenzia(testo, q = stato.q) {
  const parole = norm(q).split(/\s+/).filter(w => w.length > 1);
  const car = [...String(testo ?? '')];
  if (!parole.length) return esc(testo);
  let n = ''; const pos = [];
  car.forEach((c, i) => { for (const k of norm(c)) { n += k; pos.push(i); } });
  const segna = car.map(() => false);
  for (const w of parole) for (let p = n.indexOf(w); p >= 0; p = n.indexOf(w, p + w.length)) for (let j = p; j < p + w.length; j++) segna[pos[j]] = true;
  let out = '', dentro = false;
  car.forEach((c, i) => { if (segna[i] !== dentro) { out += dentro ? '</mark>' : '<mark>'; dentro = segna[i]; } out += esc(c); });
  return out + (dentro ? '</mark>' : '');
}
const scadeTesto = b => { const g = giorni(b.scadenza); return g === 0 ? 'scade oggi' : g === 1 ? 'scade domani' : `scade tra ${g} giorni`; };

function disegnaElenco() {
  const lista = BANDI.filter(b => passa(b));
  if (stato.ordine === 'pubblicato') lista.sort((a, b) => (b.pubblicato || '').localeCompare(a.pubblicato || '') || a.scadenza.localeCompare(b.scadenza));
  else lista.sort((a, b) => a.scadenza.localeCompare(b.scadenza) || (a.ora || '').localeCompare(b.ora || ''));
  $('#conteggio').textContent = lista.length === 1 ? '1 bando aperto' : `${numero(lista.length)} bandi aperti`;

  const attivi = [];
  if (stato.q) attivi.push(['q', `“${stato.q}”`]);
  for (const t of stato.tipi) attivi.push(['tipo:' + t, t]);
  for (const k of FILTRI) if (stato[k]) attivi.push([k, stato[k]]);
  $('#attivi').innerHTML = attivi.map(([k, v]) => `<button type="button" class="attivo" data-togli="${esc(k)}" aria-label="Togli filtro ${esc(v)}">${esc(v)} ${ICONE.x}</button>`).join('');
  $('#azzera').hidden = !attivi.length;
  $('#n-filtri').textContent = attivi.length ? ` (${attivi.length})` : '';
  $('#mostra-n').textContent = lista.length === 1 ? 'Mostra 1 bando' : `Mostra ${numero(lista.length)} bandi`;

  if (!lista.length) {
    // molti bandi (tutorato, collaborazioni) non indicano area né settore: dillo invece di mostrare solo zero
    const disc = { area: stato.area, gsd: stato.gsd, ssd: stato.ssd };
    let senzaDisc = 0;
    if (disc.area || disc.gsd || disc.ssd) { Object.assign(stato, { area: '', gsd: '', ssd: '' }); senzaDisc = BANDI.filter(b => passa(b) && !b.area && !b._gsd.length && !b._ssd.length).length; Object.assign(stato, disc); }
    const nota = senzaDisc ? `<br>${senzaDisc === 1 ? '1 bando' : numero(senzaDisc) + ' bandi'} con gli altri filtri non ${senzaDisc === 1 ? 'indica' : 'indicano'} area né settore: <button type="button" class="link" data-togli-disciplina>togli area e settori</button> per vederli.` : '';
    $('#elenco').innerHTML = `<li class="vuoto"><strong>Nessun bando aperto con questi filtri</strong>Prova a togliere un filtro o a cercare una parola più generale.${nota}<br><button type="button" class="altri" data-azzera>Azzera i filtri</button></li>`;
    $('#altri').hidden = true;
    return;
  }
  $('#elenco').innerHTML = lista.slice(0, stato.mostra).map(b => `
    <li><button type="button" class="riga" data-id="${esc(b.id)}" ${b.id === stato.aperto ? 'aria-current="true"' : ''}>
      ${timbro(b)}
      <span class="riga-testo">
        <span class="titolo">${evidenzia(b.titolo)}<span class="vh">, ${scadeTesto(b)}, il ${dataIt(b.scadenza)}</span></span>
        <span class="dove">${evidenzia(b.ateneo)}${b.dipartimento ? ', ' + evidenzia(b.dipartimento) : ''}</span>
        <span class="protocollo">${protocollo(b)}${b.pubblicato ? `, <span style="white-space:nowrap">affisso il ${esc(dataIt(b.pubblicato))}</span>` : ''}</span>
        <span class="etichette"><span class="etichetta tipo">${esc(b.tipo)}</span>${b.regione !== ENTI ? `<span class="etichetta regione">${esc(b.regione)}</span>` : ''}${(b.ssd || []).slice(0, 2).map(s => `<span class="etichetta">${esc(s)}</span>`).join('')}</span>
      </span>
    </button></li>`).join('');
  const restano = lista.length - stato.mostra;
  $('#altri').hidden = restano <= 0;
  $('#altri').textContent = `Mostra altri ${numero(Math.min(PASSO, restano))} (ne restano ${numero(restano)})`;
}

function campo(nome, valore, mancante = 'non indicato dalla fonte: vedi il bando') {
  return `<dt>${esc(nome)}</dt><dd>${valore ? valore : `<span class="manca">${esc(mancante)}</span>`}</dd>`;
}

function disegnaDettaglio() {
  const box = $('#dettaglio');
  const b = BANDI.find(x => x.id === stato.aperto);
  if (!b) { box.hidden = true; return; }
  const url = linkSicuro(b.url);
  const fonte = linkSicuro(b.urlFonte);
  const g = giorni(b.scadenza);
  box.innerHTML = `
    <div class="dett-testa"><span>${protocollo(b)}</span><button type="button" class="chiudi" data-chiudi>${ICONE.chiudi} Chiudi</button></div>
    <div class="dett-corpo">
      <h2 id="dett-titolo">${evidenzia(b.titolo)}</h2>
      <div class="dett-timbro">${timbro(b)}<p><strong>${g === 0 ? 'Scade oggi' : `Scade il ${dataIt(b.scadenza)}`}${b.ora ? ' alle ' + esc(b.ora) : ''}</strong>${g > 1 ? `mancano ${g} giorni` : g === 1 ? 'manca 1 giorno' : 'ultimo giorno utile'}</p></div>
      <div class="azioni">
        ${url ? `<a class="primario" href="${esc(url)}" target="_blank" rel="noopener">Vai al bando ufficiale ${ICONE.esterno}</a>` : ''}
        ${fonte && fonte !== url ? `<a class="secondario" href="${esc(fonte)}" target="_blank" rel="noopener">Scheda su ${esc(b.fonte)} ${ICONE.esterno}</a>` : ''}
        ${(b.altriLink || []).filter(l => linkSicuro(l.url)).map(l => `<a class="secondario" href="${esc(l.url)}" target="_blank" rel="noopener">Anche su ${esc(l.fonte)} ${ICONE.esterno}</a>`).join('')}
      </div>
      <dl class="scheda">
        ${campo('Tipo', esc(b.tipo))}
        ${campo('Ateneo', esc(b.ateneo))}
        ${campo('Dipartimento', esc(b.dipartimento))}
        ${campo('Regione', esc(b.regione))}
        ${campo('Area', esc(b.area))}
        ${campo('Settori (SSD)', esc((b.ssd || []).join(', ')))}
        ${campo('Referente', esc(b.referente), 'di solito è nel PDF del bando')}
        ${campo('Contatto', b.contatto ? `<a href="mailto:${esc(b.contatto)}">${esc(b.contatto)}</a>` : '')}
        ${campo('Pubblicato', esc(dataIt(b.pubblicato)))}
        ${campo('Posti', b.posti ? esc(b.posti) : '')}
      </dl>
      ${b.descrizione ? `<p class="descrizione">${esc(b.descrizione)}</p>` : ''}
      <p class="nota">Fa fede solo il bando ufficiale: controlla requisiti e modalità di domanda sul documento dell'ateneo.</p>
    </div>`;
  box.hidden = false;
  box.setAttribute('aria-labelledby', 'dett-titolo');
  box.scrollTop = 0;
}

function aggiorna({ elenco = true } = {}) {
  scriviHash();
  disegnaChip();
  disegnaSelettori();
  disegnaMappa();
  if (elenco) disegnaElenco();
  disegnaDettaglio();
}

// ---------- Eventi ----------
function apri(id) {
  stato.aperto = id;
  aggiorna();
  $('#dettaglio .chiudi')?.focus();
}
function chiudi() {
  const id = stato.aperto;
  stato.aperto = '';
  aggiorna();
  document.querySelector(`.riga[data-id="${CSS.escape(id)}"]`)?.focus();
}
// Su telefono i filtri sono un pannello dal basso (vedi style.css, .filtri-aperti)
function pannelloFiltri(apri) {
  const f = $('#filtri');
  document.body.classList.toggle('filtri-aperti', apri);
  $('#apri-filtri').setAttribute('aria-expanded', apri);
  if (apri) { f.setAttribute('role', 'dialog'); f.setAttribute('aria-modal', 'true'); f.querySelector('.chiudi-filtri').focus(); }
  else { f.removeAttribute('role'); f.removeAttribute('aria-modal'); $('#apri-filtri').focus(); }
}
function filtra(fn) { fn(); stato.mostra = PASSO; aggiorna(); }
function azzera() { filtra(() => { stato.q = ''; for (const k of FILTRI) stato[k] = ''; stato.tipi.clear(); }); }

function eventi() {
  let t;
  $('#q').addEventListener('input', e => { clearTimeout(t); t = setTimeout(() => filtra(() => { stato.q = e.target.value.trim(); }), 180); });
  $('#cerca').addEventListener('submit', e => e.preventDefault());
  document.addEventListener('click', e => {
    const el = e.target.closest('[data-tipo],[data-regione],[data-togli],[data-azzera],[data-chiudi],[data-togli-disciplina],[data-vai-mappa],.riga,#altri,#mostra-mappa');
    if (!el) return;
    if (el.dataset.tipo) filtra(() => stato.tipi.has(el.dataset.tipo) ? stato.tipi.delete(el.dataset.tipo) : stato.tipi.add(el.dataset.tipo));
    else if (el.dataset.regione) filtra(() => { stato.regione = stato.regione === el.dataset.regione ? '' : el.dataset.regione; });
    else if (el.dataset.togli) filtra(() => { const k = el.dataset.togli; if (k.startsWith('tipo:')) stato.tipi.delete(k.slice(5)); else stato[k] = ''; });
    else if ('azzera' in el.dataset || el.id === 'azzera') azzera();
    else if ('togliDisciplina' in el.dataset) filtra(() => { stato.area = ''; stato.gsd = ''; stato.ssd = ''; });
    else if ('chiudi' in el.dataset) chiudi();
    else if (el.classList.contains('riga')) apri(el.dataset.id);
    else if (el.id === 'altri') { stato.mostra += PASSO; disegnaElenco(); }
    else if ('vaiMappa' in el.dataset) { const m = $('#mappa-box'); if (getComputedStyle(m).display === 'none') { m.classList.add('aperta'); $('#mostra-mappa').setAttribute('aria-expanded', true); } chiudi(); if (stretto.matches) $('#menu').open = false; }
    else if (el.id === 'mostra-mappa') { const m = $('#mappa-box'); const on = m.classList.toggle('aperta'); el.setAttribute('aria-expanded', on); }
  });
  $('#f-regione').addEventListener('change', e => filtra(() => { stato.regione = e.target.value; }));
  $('#f-area').addEventListener('change', e => filtra(() => { stato.area = e.target.value; if (stato.gsd && areaDiGsd(stato.gsd) !== stato.area && stato.area) { stato.gsd = ''; stato.ssd = ''; } }));
  $('#azzera').addEventListener('click', azzera);
  $('#apri-filtri').addEventListener('click', () => pannelloFiltri(true));
  for (const b of document.querySelectorAll('[data-chiudi-filtri]')) b.addEventListener('click', () => pannelloFiltri(false));
  creaCombo('ateneo', false);
  creaCombo('dip', true);
  creaCombo('gsd', false);
  creaCombo('ssd', false);
  $('#ordine').addEventListener('change', e => filtra(() => { stato.ordine = e.target.value; }));
  const mappa = $('#mappa');
  const scegliRegione = p => { const r = REGIONI[+p.id.slice(1) - 1]; filtra(() => { stato.regione = stato.regione === r ? '' : r; }); };
  mappa.addEventListener('click', e => { const p = e.target.closest('path[id]'); if (p) scegliRegione(p); });
  mappa.addEventListener('keydown', e => { const p = e.target.closest('path[id]'); if (p && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); scegliRegione(p); } });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (document.body.classList.contains('filtri-aperti')) pannelloFiltri(false);
    else if (stato.aperto) chiudi();
  });
  window.addEventListener('hashchange', () => { leggiHash(); aggiorna(); });
}

function quando(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  const g = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(d);
  const ora = d.toLocaleTimeString('it-IT', { timeZone: 'Europe/Rome', hour: '2-digit', minute: '2-digit' });
  return g === oggi ? `oggi alle ${ora}` : `il ${dataIt(g)} alle ${ora}`;
}

const stretto = matchMedia('(max-width: 900px)');
(async () => {
  for (const p of document.querySelectorAll('#mappa path[id]')) { p.setAttribute('tabindex', '0'); p.setAttribute('role', 'button'); p.append(document.createElementNS('http://www.w3.org/2000/svg', 'title')); }
  // su telefono il menu della famiglia Jazz parte chiuso
  if (stretto.matches) $('#menu').open = false;
  leggiHash();
  eventi();
  const mostra = (dati, nota) => {
    BANDI = prepara(dati.bandi || []);
    $('#stato-dati').innerHTML = `<strong>${numero(BANDI.length)} bandi aperti</strong> in tutta Italia, aggiornati ${quando(dati.aggiornato)}${nota}`;
    aggiorna();
  };
  const copia = window.JAZZBANDO_SNAPSHOT;
  if (copia?.bandi?.length) mostra(copia, '. Copia locale, cerco i dati più recenti…');
  try { mostra(await caricaLive(), ''); }
  catch {
    if (copia?.bandi?.length) mostra(copia, '. Copia locale: il servizio live non risponde');
    else {
      $('#stato-dati').textContent = 'Non riesco a caricare i bandi. Controlla la connessione e ricarica la pagina.';
      $('#elenco').innerHTML = '<li class="vuoto"><strong>Bandi non disponibili</strong>Né il servizio live né la copia locale rispondono.</li>';
    }
  }
})();

// Tema chiaro o scuro: il chiaro è il default, la scelta resta salvata (chiave condivisa dalle app Jazz)
function tema(t) {
  document.documentElement.dataset.tema = t;
  document.querySelectorAll('[data-tema-scegli]').forEach(b => b.setAttribute('aria-pressed', b.dataset.temaScegli === t));
}
tema(document.documentElement.dataset.tema || 'chiaro');
document.querySelectorAll('[data-tema-scegli]').forEach(b => b.addEventListener('click', () => { localStorage.setItem('jazz-tema', b.dataset.temaScegli); tema(b.dataset.temaScegli); }));
