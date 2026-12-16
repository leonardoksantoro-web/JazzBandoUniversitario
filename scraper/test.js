// Controlli dei parser: node scraper/test.js
const assert = require('assert');
const fs = require('fs');
const c = require('./core');

assert.deepStrictEqual(c.ateneo('Univ. MILANO-BICOCCA'), { ateneo: 'Università di Milano-Bicocca', regione: 'Lombardia' });
assert.strictEqual(c.ateneo('PIEMONTE ORIENTALE').regione, 'Piemonte');
assert.strictEqual(c.ateneo('Politecnico MILANO').ateneo, 'Politecnico di Milano');
assert.strictEqual(c.ateneo('ROMA &quot;La Sapienza&quot;').ateneo, 'Sapienza Università di Roma');
assert.strictEqual(c.ateneo('Univ. CAMPANIA - “L. VANVITELLI”').regione, 'Campania');
assert.strictEqual(c.ateneo('Univ.Stran.REGGIO C.').regione, 'Calabria');
assert.strictEqual(c.ateneo('unibo').ateneo, 'Università di Bologna');
assert.strictEqual(c.ateneo('CNR - Istituto Nanoscienze').regione, null);

assert.strictEqual(c.tipo('Incarico di tutor d’aula per il corso di perfezionamento'), 'Tutorato');
assert.strictEqual(c.tipo('Affidamento di insegnamento a contratto art. 23'), 'Docenza a contratto');
assert.strictEqual(c.tipo('INCARICO POST-DOC EX ART. 22-BIS L. 240/10'), 'Post-doc');
assert.strictEqual(c.tipo('1 posto da ricercatore a tempo determinato in Tenure Track'), 'Ricercatore (RTT/RTD)');
assert.strictEqual(c.tipo('Progetto qualsiasi', 'Dottorato'), 'Dottorato');

assert.deepStrictEqual(c.settori('SSD IINF-05/A - GSD 09/IINF-05 e FIS/06 e SECS-P/01'), ['IINF-05/A', 'FIS/06', 'SECS-P/01']);
assert.strictEqual(c.area('GSD 09/IINF-05', ['IINF-05/A']), "Ingegneria industriale e dell'informazione");
assert.strictEqual(c.area('', ['M-PED/01']), 'Scienze storiche, filosofiche, pedagogiche e psicologiche');
assert.strictEqual(c.dipartimento('INCARICO POST-DOC – Dipartimento Informatica - Scienza e Ingegneria - SSD IINF-05/A'), 'Dipartimento Informatica');
assert.strictEqual(c.dipartimento('CONTRATTO DI RICERCA - DIPARTIMENTO DI FILOLOGIA CLASSICA E ITALIANISTICA - SSD INFO-01/A'), 'DIPARTIMENTO DI FILOLOGIA CLASSICA E ITALIANISTICA');

const lista = '<em class="aperto"> scade il 02/02/2027 - alle ore 12:00</em><br /><strong>Univ. BOLZANO</strong><br />Titolo: <a href="/incarichipostdoc.php/public/fellowship/id_fellow/318150">Processi agentici</a><br /><strong>S.S.D. Informatica INFO-01/A</strong><br />Numero posti: 1 </p>';
const [m] = c.parseListaMUR(lista, 'incarichipostdoc.php/public/cercaFellowship', 'Post-doc');
assert.strictEqual(m.id, 'mur-incarichipostdoc-318150');
assert.strictEqual(m.scadenza, '2027-02-02');
assert.strictEqual(m.posti, 1);
assert.deepStrictEqual(m.ssd, ['INFO-01/A']);

const pica = '<a href="/unibo/incarichipd2026-94/" class="card"><div class="card_info"><h1 class="search_title">POST-DOC – Dipartimento di Architettura - SSD CEAR-08/D</h1><div class="default_call-data"><span><i class="glyphicon glyphicon-time"></i> 15-12-2026 10:00</span><span><i class="glyphicon glyphicon-time"></i> 29-12-2026 12:00</span><span><i class="glyphicon glyphicon-th" aria-hidden="true"></i> Incarichi post-doc</span></div></div></a><a href="/unibo/x/" class="card scaduto"><h1 class="search_title">vecchio</h1></a>';
const p = c.parsePICA(pica, 'unibo');
assert.strictEqual(p.length, 1);
assert.strictEqual(p[0].scadenza, '2026-12-29');
assert.strictEqual(p[0].pubblicato, '2026-12-15');
assert.strictEqual(p[0].tipo, 'Post-doc');

// Scaduti fuori: il 14 dicembre sparisce il 15.
assert.deepStrictEqual(c.soloAttivi([{ scadenza: '2026-12-14' }, { scadenza: '2026-12-15' }], '2026-12-15'), [{ scadenza: '2026-12-15' }]);

assert.strictEqual(c.bando({titolo:'x', ente:'unibo', dipartimento:'DIPARTIMENTO DI CHIMICA E BIOLOGIA', scadenza:'2027-01-01'}).dipartimento, 'Dipartimento di Chimica e Biologia');
assert.strictEqual(c.bando({titolo:'CONCORSO A N. 1 CONTRATTO DI RICERCA, SSD IINF-05/A, UNIVERSITÀ "LUIGI BOCCONI" DI MILANO', ente:'unibo', scadenza:'2027-01-01'}).titolo, 'Concorso a n. 1 contratto di ricerca, SSD IINF-05/A, università "Luigi Bocconi" di Milano');
assert.strictEqual(c.tipo('Incarichi di insegnamento nei percorsi di formazione iniziale degli insegnanti'), 'Docenza a contratto');
assert.strictEqual(c.tipo('Ammissione ai percorsi di formazione iniziale 60 CFU'), 'Ammissione a corsi');
assert.strictEqual(c.tipo('Percorsi abilitanti 30 CFU: bando'), 'Ammissione a corsi');
assert.strictEqual(c.tipo('Bando borse di collaborazione studenti 150 ore'), 'Collaborazione');
// albi compatibili col nodo Code di n8n: niente require, URL, Buffer, TextDecoder, process
for (const f of fs.readdirSync(__dirname + '/albi').filter(f => f.endsWith('.js') && f !== 'index.js')) {
  const s = fs.readFileSync(__dirname + '/albi/' + f, 'utf8');
  assert.ok(!/\brequire\(|new URL\(|\bBuffer\.|TextDecoder|\bprocess\./.test(s), 'albo non compatibile con n8n: ' + f);
}
assert.deepStrictEqual(c.settori('Bando BR/08 e BORSA/42, SSD SECS-P/01 e IINF-05/A'), ['IINF-05/A', 'SECS-P/01']);
assert.strictEqual(c.tipo("Bando di concorso per l'assegnazione del premio di laurea in memoria"), 'Premi e mobilità per studenti');
assert.strictEqual(c.tipo('Bando Erasmus+ BIP di Ateneo'), 'Premi e mobilità per studenti');
assert.strictEqual(c.tipo('Bando per n. 1 incarico professionale - responsabile prof.ssa'), 'Collaborazione');
assert.strictEqual(c.tipo('Avviso pubblico per la selezione di 2 operatori teatrali'), 'Collaborazione');
assert.strictEqual(c.tipo('Bando per 3 assegni di ricerca'), 'Assegno di ricerca');
// Il codice dei nodi n8n deve compilare (gli escape si perdono facilmente nei template string)
const wf = require('path').join(__dirname, '..', 'n8n', 'workflow.json');
if (fs.existsSync(wf)) for (const n of JSON.parse(fs.readFileSync(wf, 'utf8')).nodes) {
  if (n.parameters && n.parameters.jsCode) new (require('vm').Script)('(async function(){' + n.parameters.jsCode + '\n})', { filename: n.name });
}
assert.strictEqual(c.tipo('Incarico di ricerca su machine learning - Tutor: Prof. Rossi'), 'Incarico di ricerca');
assert.strictEqual(c.tipo('Bando per attività di tutorato didattico'), 'Tutorato');
assert.strictEqual(c.tipo('Incarico di lavoro autonomo occasionale per il master in ingegneria della ricerca'), 'Collaborazione');
assert.strictEqual(c.tipo('Incarichi di lavoro autonomo per attività di tutorato'), 'Tutorato');
// deduplica: senza SSD restano entrambi, salvo conferma di doppioni.js (uno a uno)
{
  const B = (id, fonte, ssd = [], tipo = 'Contratto di ricerca') => ({ id, ateneo: 'Università Bocconi', scadenza: '2026-12-30', tipo, ssd, fonte, url: id });
  const lista = () => [B('m1', 'MUR', ['ECON-01/A']), B('m2', 'MUR', ['ECON-04/A']), B('a1', 'Albo Bocconi'), B('a2', 'Albo Bocconi')];
  assert.strictEqual(c.deduplica(lista()).length, 4);
  assert.strictEqual(c.deduplica(lista(), { a1: 'm2', m2: 'a1' }).length, 3);
  assert.strictEqual(c.deduplica([B('m1', 'MUR', ['ECON-01/A']), B('p1', 'PICA', ['ECON-04/A'])]).length, 2);
  assert.strictEqual(c.deduplica([B('m1', 'MUR', ['ECON-01/A']), B('p1', 'PICA', ['ECON-01/A'])]).length, 1);
  assert.strictEqual(c.candidati(lista()).length, 4);
  assert.strictEqual(c.candidati([B('m1', 'MUR', ['X']), B('p1', 'PICA', ['Y'])]).length, 0);
}
// doppioni: stesso link specifico = uguali; link da una pagina elenco o nessuna prova = restano entrambi
{
  const { confronta } = require('./doppioni');
  const a = { url: 'https://x.it/bando?id=1', titolo: 'Contratto di ricerca A' }, b = { url: 'https://y.it/b/7', titolo: 'Incarico B' };
  const conta = new Map([['x.it/bando?id=1', 1], ['y.it/b/7', 1], ['x.it/bando?id=2', 1]]);
  assert.strictEqual(confronta(a, { testo: '', link: ['x.it/bando?id=1', 'y.it/b/7'] }, b, { testo: '', link: [] }, conta).esito, 'uguali');
  assert.strictEqual(confronta(a, { testo: '', link: ['x.it/bando?id=1', 'y.it/b/7', 'x.it/bando?id=2'] }, b, { testo: '', link: [] }, conta).esito, 'incerto');
  assert.strictEqual(confronta(a, { testo: '', link: [] }, b, { testo: '', link: [] }, conta).esito, 'incerto');
  assert.strictEqual(confronta(a, { testo: '', link: [] }, { ...b, url: a.url }, { testo: '', link: [] }, new Map([['x.it/bando?id=1', 2]])).esito, 'uguali');
  // nel dettaglio ogni allegato conta a sé: lo stesso codice in testa a un allegato basta
  const { confrontaTutto } = require('./doppioni');
  assert.strictEqual(confrontaTutto(a, { docs: ['pagina', 'Bando codice concorso RTT2026X'], link: [] }, b, { docs: ['codice concorso RTT2026X'], link: [] }, conta).esito, 'uguali');
  assert.strictEqual(confrontaTutto(a, { docs: ['pagina'], link: [] }, b, { docs: ['altro'], link: [] }, conta).esito, 'incerto');
}
// 'affidamento di una borsa' è una borsa, non una docenza
assert.strictEqual(c.tipo("decreto-bando per l'affidamento di 1 borsa di studio"), 'Borsa di ricerca');
assert.strictEqual(c.tipo('affidamento incarico di insegnamento'), 'Docenza a contratto');
// n8n riconosce gli albi dal prefisso 'albo-<slug>-': nessuno slug può iniziare con un altro slug + '-'
{
  const py = require('fs').readdirSync(require('path').join(__dirname, 'albi-py')).filter(f => /^[a-z0-9-]+\.py$/.test(f) && f !== 'run.py').map(f => f.slice(0, -3));
  const tutti = [...require('./albi').ALBI.map(a => a.slug), ...py];
  for (const a of tutti) for (const b of tutti) assert.ok(a === b || !b.startsWith(a + '-'), 'slug in conflitto: ' + a + ' / ' + b);
}
console.log('ok: tutti i controlli passati');
