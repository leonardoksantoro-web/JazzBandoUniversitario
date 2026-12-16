// JazzBandoUniversitario · raccolta e normalizzazione dei bandi.
// Lo stesso file gira in locale (node) e dentro il nodo Code di n8n (incollato in testa al codice del nodo).
// Nessuna dipendenza: riceve una funzione get(url) che restituisce testo o JSON.

const REGIONI = ['Piemonte', "Valle d'Aosta", 'Lombardia', 'Trentino-Alto Adige', 'Veneto', 'Friuli-Venezia Giulia', 'Liguria', 'Emilia-Romagna', 'Toscana', 'Umbria', 'Marche', 'Lazio', 'Abruzzo', 'Molise', 'Campania', 'Puglia', 'Basilicata', 'Calabria', 'Sicilia', 'Sardegna'];

// [regex sul nome o codice normalizzato, nome canonico, regione]. Il primo che combacia vince: i casi specifici stanno prima.
const ATENEI = [
  [/politecnico.*torino|polito/, 'Politecnico di Torino', 'Piemonte'],
  [/piemonte orientale|uniupo/, 'Università del Piemonte Orientale', 'Piemonte'],
  [/scienze gastronomiche|pollenzo|unisg/, 'Università di Scienze Gastronomiche', 'Piemonte'],
  [/\bsaa\b|saamanagement/, 'SAA School of Management', 'Piemonte'],
  [/torino|\bunito\b/, 'Università di Torino', 'Piemonte'],
  [/aosta|univda/, "Università della Valle d'Aosta", "Valle d'Aosta"],
  [/politecnico.*milano|polimi/, 'Politecnico di Milano', 'Lombardia'],
  [/bicocca|unimib/, 'Università di Milano-Bicocca', 'Lombardia'],
  [/bocconi/, 'Università Bocconi', 'Lombardia'],
  [/liuc|cattaneo/, 'LIUC Università Cattaneo', 'Lombardia'],
  [/\bcatt|sacro cuore|unicatt/, 'Università Cattolica del Sacro Cuore', 'Lombardia'],
  [/iulm/, 'Università IULM', 'Lombardia'],
  [/humanitas|^ht$/, 'Humanitas University', 'Lombardia'],
  [/san raffaele roma|uniroma5/, 'Università Telematica San Raffaele Roma', 'Lazio'],
  [/san raffaele|unisr/, 'Università Vita-Salute San Raffaele', 'Lombardia'],
  [/ecampus/, 'Università eCampus', 'Lombardia'],
  [/milano|\bunimi\b/, 'Università di Milano', 'Lombardia'],
  [/bergamo|unibg/, 'Università di Bergamo', 'Lombardia'],
  [/brescia|unibs/, 'Università di Brescia', 'Lombardia'],
  [/iuss/, 'Scuola Universitaria Superiore IUSS Pavia', 'Lombardia'],
  [/pavia|unipv/, 'Università di Pavia', 'Lombardia'],
  [/insubria|uninsubria|unins\b/, "Università dell'Insubria", 'Lombardia'],
  [/bolzano|unibz/, 'Libera Università di Bolzano', 'Trentino-Alto Adige'],
  [/trento|unitn/, 'Università di Trento', 'Trentino-Alto Adige'],
  [/iuav/, 'Università IUAV di Venezia', 'Veneto'],
  [/venezia|foscari|\bunive\b/, "Università Ca' Foscari Venezia", 'Veneto'],
  [/padova|unipd/, 'Università di Padova', 'Veneto'],
  [/verona|univr/, 'Università di Verona', 'Veneto'],
  [/sissa/, 'SISSA Trieste', 'Friuli-Venezia Giulia'],
  [/trieste|\bunits\b/, 'Università di Trieste', 'Friuli-Venezia Giulia'],
  [/udine|uniud/, 'Università di Udine', 'Friuli-Venezia Giulia'],
  [/genova|unige/, 'Università di Genova', 'Liguria'],
  [/bologna|unibo/, 'Università di Bologna', 'Emilia-Romagna'],
  [/modena|unimore/, 'Università di Modena e Reggio Emilia', 'Emilia-Romagna'],
  [/parma|\bunipr\b/, 'Università di Parma', 'Emilia-Romagna'],
  [/ferrara|unife/, 'Università di Ferrara', 'Emilia-Romagna'],
  [/normale|\bsns\b|norm\.? sup/, 'Scuola Normale Superiore', 'Toscana'],
  [/s\.? ?anna|sant.?anna|santanna|sssup/, "Scuola Superiore Sant'Anna", 'Toscana'],
  [/\bimt\b|imtlucca|lucca/, 'Scuola IMT Alti Studi Lucca', 'Toscana'],
  [/stran.*siena|unistrasi/, 'Università per Stranieri di Siena', 'Toscana'],
  [/siena|\bunisi\b/, 'Università di Siena', 'Toscana'],
  [/pisa|\bunipi\b/, 'Università di Pisa', 'Toscana'],
  [/firenze|unifi/, 'Università di Firenze', 'Toscana'],
  [/stran.*perugia|unistrapg/, 'Università per Stranieri di Perugia', 'Umbria'],
  [/perugia|unipg/, 'Università di Perugia', 'Umbria'],
  [/politecnica.*marche|univpm|marche/, 'Università Politecnica delle Marche', 'Marche'],
  [/camerino|\bunicam\b|uicam/, 'Università di Camerino', 'Marche'],
  [/macerata|unimc/, 'Università di Macerata', 'Marche'],
  [/urbino|uniurb/, 'Università di Urbino Carlo Bo', 'Marche'],
  [/tor vergata|uniroma2/, 'Università di Roma Tor Vergata', 'Lazio'],
  [/roma tre|uniroma3/, 'Università Roma Tre', 'Lazio'],
  [/foro italico|uniroma4/, 'Università di Roma Foro Italico', 'Lazio'],
  [/unitelma/, 'Unitelma Sapienza', 'Lazio'],
  [/sapienza|uniroma1/, 'Sapienza Università di Roma', 'Lazio'],
  [/luiss/, 'LUISS Guido Carli', 'Lazio'],
  [/lumsa/, 'Università LUMSA', 'Lazio'],
  [/campus bio|unicampus/, 'Università Campus Bio-Medico di Roma', 'Lazio'],
  [/tuscia|viterbo|unitus/, 'Università della Tuscia', 'Lazio'],
  [/cassino|unicas/, 'Università di Cassino e del Lazio Meridionale', 'Lazio'],
  [/link campus|unilink/, 'Link Campus University', 'Lazio'],
  [/unint|studi internazionali di roma/, 'UNINT Università degli Studi Internazionali di Roma', 'Lazio'],
  [/europea di roma|\buer\b|unier/, 'Università Europea di Roma', 'Lazio'],
  [/camillus/, 'UniCamillus', 'Lazio'],
  [/guglielmo marconi|unimarconi/, 'Università Telematica Guglielmo Marconi', 'Lazio'],
  [/mercatorum/, 'Universitas Mercatorum', 'Lazio'],
  [/\biul\b|iuline/, 'IUL Università Telematica', 'Toscana'],
  [/gran sasso|gssi/, 'Gran Sasso Science Institute', 'Abruzzo'],
  [/aquila|univaq|uniaq/, "Università dell'Aquila", 'Abruzzo'],
  [/leonardo da vinci|unidav/, 'Università Telematica Leonardo da Vinci', 'Abruzzo'],
  [/chieti|pescara|\bunich\b/, "Università di Chieti-Pescara", 'Abruzzo'],
  [/teramo|\bunite\b/, 'Università di Teramo', 'Abruzzo'],
  [/molise|unimol/, 'Università del Molise', 'Molise'],
  [/parthenope/, 'Università di Napoli Parthenope', 'Campania'],
  [/orientale|\bunior\b/, "Università di Napoli L'Orientale", 'Campania'],
  [/vanvitelli|unicampania/, 'Università della Campania Luigi Vanvitelli', 'Campania'],
  [/suor orsola|unisob/, 'Università Suor Orsola Benincasa', 'Campania'],
  [/scuola sup.*mer|meridionale|^ssm$/, 'Scuola Superiore Meridionale', 'Campania'],
  [/pegaso/, 'Università Telematica Pegaso', 'Campania'],
  [/giustino fortunato|unifortunato/, 'Università Telematica Giustino Fortunato', 'Campania'],
  [/sannio|benevento/, 'Università del Sannio', 'Campania'],
  [/salerno|\bunisa\b/, 'Università di Salerno', 'Campania'],
  [/napoli|federico|\bunina\b/, 'Università di Napoli Federico II', 'Campania'],
  [/politecnico.*bari|poliba/, 'Politecnico di Bari', 'Puglia'],
  [/\blum\b|degennaro/, 'Università LUM Giuseppe Degennaro', 'Puglia'],
  [/bari|\buniba\b/, 'Università di Bari Aldo Moro', 'Puglia'],
  [/foggia|unifg/, 'Università di Foggia', 'Puglia'],
  [/salento|lecce|unisalento/, 'Università del Salento', 'Puglia'],
  [/basilicata|unibas/, 'Università della Basilicata', 'Basilicata'],
  [/mediterranea|unirc/, 'Università Mediterranea di Reggio Calabria', 'Calabria'],
  [/stran.*reggio/, 'Università per Stranieri Dante Alighieri', 'Calabria'],
  [/magna|catanzaro|unicz/, 'Università Magna Græcia di Catanzaro', 'Calabria'],
  [/calabria|unical/, 'Università della Calabria', 'Calabria'],
  [/kore|enna|\buke\b/, 'Università Kore di Enna', 'Sicilia'],
  [/palermo|\bunipa\b/, 'Università di Palermo', 'Sicilia'],
  [/catania|unict/, 'Università di Catania', 'Sicilia'],
  [/messina|\bunime\b/, 'Università di Messina', 'Sicilia'],
  [/cagliari|\bunica\b/, 'Università di Cagliari', 'Sardegna'],
  [/sassari|uniss/, 'Università di Sassari', 'Sardegna'],
];

// Codici PICA (pica.cineca.it/<codice>/) degli atenei. Gli altri codici (enti, conservatori, regioni) non sono università.
const PICA = ['bocconi', 'gssi', 'humanitas', 'imtlucca', 'iuav', 'iulm', 'iuss', 'luiss', 'poliba', 'santanna', 'sissa', 'sns', 'ssm', 'uniba', 'unibas', 'unibg', 'unibo', 'unibs', 'unica', 'unical', 'unicam', 'unicampania', 'unicampus', 'unicas', 'unicatt', 'unich', 'unicz', 'unier', 'unife', 'unifg', 'unige', 'unilink', 'unimc', 'unime', 'unimercatorum', 'unimib', 'unimol', 'unimore', 'unina', 'uninsubria', 'unior', 'unipa', 'uniparthenope', 'unipd', 'unipegaso', 'unipg', 'unipi', 'unipr', 'unipv', 'uniroma1', 'uniroma2', 'unisa', 'unisi', 'unisr', 'uniss', 'unistrapg', 'unistrasi', 'unite', 'unito', 'units', 'uniud', 'uniupo', 'uniurb', 'univaq', 'univda', 'unive', 'univr', 'ecampus'];

// Categorie del portale MUR (bandi.mur.gov.it): percorso, campo stato, tipo.
const MUR = [
  ['doctorate.php/public/cercaFellowship', 'jf_comp_status_id', 'Dottorato'],
  ['bandi.php/public/cercaFellowship', 'jf_comp_status_id', 'Assegno di ricerca'],
  ['contrattidiricerca.php/public/cercaFellowship', 'jf_comp_status_id', 'Contratto di ricerca'],
  ['incarichidiricerca.php/public/cercaFellowship', 'jf_comp_status_id', 'Incarico di ricerca'],
  ['incarichipostdoc.php/public/cercaFellowship', 'jf_comp_status_id', 'Post-doc'],
  ['jobs.php/public/cercaJobs', 'jv_comp_status_id', 'Ricercatore (RTT/RTD)'],
  ['profcalls.php/public/cercaJobs', 'jv_comp_status_id', 'Professore'],
  ['tecno.php/public/cercaJobs', 'jv_comp_status_id', 'Tecnologo'],
];

const TIPI = ['Dottorato', 'Assegno di ricerca', 'Contratto di ricerca', 'Incarico di ricerca', 'Post-doc', 'Borsa di ricerca', 'Ricercatore (RTT/RTD)', 'Professore', 'Tecnologo', 'Docenza a contratto', 'Didattica integrativa', 'Tutorato', 'Collaborazione', 'Personale tecnico-amministrativo', 'Tirocinio', 'Ammissione a corsi', 'Premi e mobilità per studenti', 'Altro'];

// Parole chiave nel titolo. Usate quando la fonte non dà già un tipo affidabile.
const PAROLE_TIPO = [
  // "incarico di lavoro autonomo ... master/ricerca" è una collaborazione, salvo che sia per tutorato o didattica
  [/lavoro autonomo(?!.*(tutor|didatti|insegnament|docenza))/, 'Collaborazione'],
  [/ammissione (ai|al) (corso|corsi|percors|master)(?!.*dottorat)/, 'Ammissione a corsi'],
  [/premi[oa]? (di|per) (laurea|studio|tesi)|\bpremi\b|erasmus|global intensives|mobilita (internazionale|studentesca|erasmus)|contribut[oi] .{0,40}student|voucher|sussidi|associazioni studentesche|call for (students|ideas)|students and staff|call for staff|ka171|mobilita per studio|contribuzione delle|accordi internazionali|progetti .{0,40}(student[ie]|dalle studentesse)/, 'Premi e mobilità per studenti'],
  [/tutor(?!\s*:|\s+(?:prof|dott|scientific))/, 'Tutorato'], // "Tutor: Prof. X" è il supervisore, non un bando di tutorato
  [/didattica integrativa|attivita integrative|didattiche integrative|integrativ[ae] (alla|della|di) didattica/, 'Didattica integrativa'],
  [/insegnament|docenza|affidament(?![^.]{0,25}\bbors)|attivita didattica|attivita didattiche|didattica curricolare|contratt[oi] di (insegnamento|docenza)|\bart\.? ?23\b/, 'Docenza a contratto'],
  // "incarichi di insegnamento nei percorsi di formazione iniziale" è docenza: i percorsi abilitanti vengono dopo
  [/percors[oi].*formazione (iniziale|insegnanti)|abilitant|\b(30|60) cfu\b|bando di ammissione|avviso di ammissione|ammissione di|finestra di iscrizione|sessione straordinaria|corso di laurea|\bmaster\b|pre.?iscrizion|posti disponibili|doppio titolo/, 'Ammissione a corsi'],
  [/dottorat|\bph\.?d\b|doctoral/, 'Dottorato'],
  [/post.?doc|22.?bis/, 'Post-doc'],
  [/assegn[oi] (di|per attivita di) ricerca/, 'Assegno di ricerca'],
  [/incarich?[oi] di ricerca/, 'Incarico di ricerca'],
  [/contratt[oi] di ricerca|\bart\.? ?22\b/, 'Contratto di ricerca'],
  [/bors[ae] di collaborazione|collaborazion[ei] (a tempo parziale )?(degli |per )?studenti|\b150 ore\b/, 'Collaborazione'], // lavoretti per studenti, non ricerca
  [/\bbors[ae]\b|\bbdr\b|fellowship/, 'Borsa di ricerca'],
  [/ricercator|\brtt|\brtd|tenure/, 'Ricercatore (RTT/RTD)'],
  [/professor|\bpost[oi] di p[oa]\b|\bp[oa] art|\bi+ fascia|prima fascia|seconda fascia|art\.? ?18\b/, 'Professore'],
  [/tecnolog[oi]\b/, 'Tecnologo'],
  [/tirocin/, 'Tirocinio'],
  [/personale tecnico|amministrativ|elevate professionalita|unita di personale|area dei (collaboratori|funzionari|operatori)|categoria [bcd]\b/, 'Personale tecnico-amministrativo'],
  [/lavoro autonomo|collaborazion|collaborator|co\.?co\.?co|incarico individuale|prestazione|incarico professionale|soggetti esperti|individuazione di (una |un |n\. ?\d+ )?(figur|soggett|espert)|operator[ei] |conferimento di (n\. ?\d+ )?incaric/, 'Collaborazione'],
];

const PICA_TIPO = [[/post.?doc/, 'Post-doc'], [/incarichi di ricerca/, 'Incarico di ricerca'], [/contratti di ricerca|art\. 22/, 'Contratto di ricerca'], [/assegni/, 'Assegno di ricerca'], [/dottorat/, 'Dottorato'], [/tecnico amministrativo|\bpta\b|non academic/, 'Personale tecnico-amministrativo'], [/borse/, 'Borsa di ricerca'], [/tirocin/, 'Tirocinio'], [/tutor/, 'Tutorato'], [/didattica|insegnament|docenza a contratto/, 'Docenza a contratto'], [/lavoratori autonomi|collaborazion/, 'Collaborazione'], [/formazione insegnanti/, 'Ammissione a corsi']];

const AREE = { 1: 'Scienze matematiche e informatiche', 2: 'Scienze fisiche', 3: 'Scienze chimiche', 4: 'Scienze della Terra', 5: 'Scienze biologiche', 6: 'Scienze mediche', 7: 'Scienze agrarie e veterinarie', 8: 'Ingegneria civile e architettura', 9: "Ingegneria industriale e dell'informazione", 10: "Scienze dell'antichità, filologico-letterarie e storico-artistiche", 11: 'Scienze storiche, filosofiche, pedagogiche e psicologiche', 12: 'Scienze giuridiche', 13: 'Scienze economiche e statistiche', 14: 'Scienze politiche e sociali' };
// Prefisso del settore scientifico (nuovo DM 2024 e vecchio) → area CUN. Il più lungo va prima.
const PREFISSI_AREA = [['M-STO', 11], ['M-FIL', 11], ['M-PED', 11], ['M-PSI', 11], ['M-DEA', 11], ['M-GGR', 11], ['M-EDF', 11], ['L-', 10], ['SECS', 13], ['ICAR', 8], ['CHIM', 3], ['IUS', 12], ['SPS', 14], ['MAT', 1], ['INF', 1], ['FIS', 2], ['GEO', 4], ['BIO', 5], ['MED', 6], ['AGR', 7], ['VET', 7], ['ING', 9], ['MATH', 1], ['INFO', 1], ['PHYS', 2], ['CHEM', 3], ['GEOS', 4], ['BIOS', 5], ['MEDS', 6], ['MVET', 7], ['CEAR', 8], ['IIND', 9], ['IINF', 9], ['HELL', 10], ['LATI', 10], ['ITAL', 10], ['ARTE', 10], ['ANGL', 10], ['FRAN', 10], ['GERM', 10], ['HISP', 10], ['HIST', 11], ['PHIL', 11], ['PAED', 11], ['PSIC', 11], ['GEOG', 11], ['GIUR', 12], ['ECON', 13], ['STAT', 13], ['GSPS', 14]].sort((a, b) => b[0].length - a[0].length);

const ENTITA = { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', nbsp: ' ', agrave: 'à', egrave: 'è', eacute: 'é', igrave: 'ì', ograve: 'ò', ugrave: 'ù', rsquo: '’', lsquo: '‘', ldquo: '“', rdquo: '”', ndash: '–', mdash: '—', hellip: '…', deg: '°', laquo: '«', raquo: '»' };
const decodifica = s => String(s || '').replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (m, c) => c[0] === '#' ? String.fromCodePoint(c[1].toLowerCase() === 'x' ? parseInt(c.slice(2), 16) : +c.slice(1)) : (ENTITA[c.toLowerCase()] ?? m));
const testo = html => decodifica(String(html || '').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim();
const norm = s => decodifica(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’‘`]/g, "'");
const dataISO = s => { const m = String(s || '').match(/(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{2,4})/); if (!m) return null; const y = m[3].length === 2 ? '20' + m[3] : m[3]; return `${y}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`; };
const PICCOLE = /^(di|e|ed|del|della|delle|dei|degli|dello|per|in|a|da|con|la|il|lo|le|gli|al|alla|alle|ai|agli|dell|d)$/;
const capitalizza = s => s.toLowerCase().replace(/[\p{L}]+/gu, (w, i) => i > 0 && PICCOLE.test(w) ? w : w[0].toUpperCase() + w.slice(1));
// Titoli tutti in MAIUSCOLO: in minuscolo con iniziale maiuscola, i codici (SSD, GSD, sigle) restano com'erano.
const NOMI = new Map([...ATENEI.map(a => a[1]), ...REGIONI, 'Milano Roma Napoli Torino Bologna Firenze Venezia Genova Bari Palermo Catania Padova Pisa Siena Luigi Aldo Moro Carlo Guglielmo Marconi Federico Italia Europa'].join(' ').split(/[\s'’-]+/).filter(w => /^\p{Lu}\p{Ll}{2,}/u.test(w) && !/^(Università|Universitas|Scuola|Politecnico|Politecnica|Studi|Superiore|Libera|Alti|Telematica|Stranieri|University|Institute|Science|Campus|Delle|Degli|Della|Del)$/.test(w)).map(w => [w.toLowerCase(), w]));
const frase = s => { const l = s.replace(/[^\p{L}]/gu, ''); const su = l && l.replace(/[^\p{Lu}]/gu, '').length / l.length > 0.6; const t = su ? s.replace(/[^\s,;:()“”"]+/gu, w => /\d/.test(w) || /^(SSD|GSD|RTT|RTD|PNRR|PRIN|CUP|ERC|UE|PO|PA|DR|DD|ICT|INFN|CNR)$/.test(w) ? w : w.toLowerCase()) : s; return (su ? t.replace(/\p{L}+/gu, w => NOMI.get(w) || w).replace(/((?:^|\s)["']|[“«‘(])(\p{Ll})/gu, (m, a, c) => a + c.toUpperCase()) : t).replace(/^\p{Ll}/u, c => c.toUpperCase()); };
// Nomi di struttura: niente MAIUSCOLO, iniziale maiuscola.
const pulisciNome = s => { if (!s) return null; const l = s.replace(/[^\p{L}]/gu, ''); const t = l && l.replace(/[^\p{Lu}]/gu, '').length / l.length > 0.6 ? capitalizza(s) : s; return t.replace(/\b(Di|E|Del|Della|Delle|Dei|Degli|Ed)\b/g, w => w.toLowerCase()).replace(/^\p{Ll}/u, c => c.toUpperCase()); };

function ateneo(nome) {
  const n = norm(nome);
  for (const [re, canonico, regione] of ATENEI) if (re.test(n)) return { ateneo: canonico, regione };
  return { ateneo: decodifica(nome).replace(/^Univ\.\s*/i, 'Università di ').trim(), regione: null };
}

function tipo(titolo, suggerito) {
  const n = norm(titolo);
  for (const [re, t] of PAROLE_TIPO) if (re.test(n)) return t;
  return suggerito || 'Altro';
}

const PREFISSI_2015 = /^(AGR|BIO|CHIM|FIS|GEO|ICAR|INF|ING-IND|ING-INF|IUS|L-ANT|L-ART|L-FIL-LET|L-LIN|L-OR|M-DEA|M-EDF|M-FIL|M-GGR|M-PED|M-PSI|M-STO|MAT|MED|SECS-P|SECS-S|SPS|VET)\/\d{2}$/;
function settori(s) {
  const t = decodifica(s);
  const nuovi = t.match(/\b[A-Z]{4}-\d{2}\/[A-Z]\b/g) || [];
  const vecchi = t.match(/\b[A-Z]{1,5}(?:-[A-Z]{1,4}){0,2}\/\d{2}\b/g) || [];
  // vecchi SSD solo con i prefissi ufficiali del 2015: "BR/08", "BORSA/42" sono codici di procedura
  return [...new Set([...nuovi, ...vecchi.filter(x => PREFISSI_2015.test(x))])];
}

function area(s, ssd) {
  const g = decodifica(s).match(/\b(\d{2})\/[A-Z]{3,5}-\d{2}\b/);
  if (g && AREE[+g[1]]) return AREE[+g[1]];
  for (const x of ssd) { const p = PREFISSI_AREA.find(([k]) => x.startsWith(k)); if (p) return AREE[p[1]]; }
  return null;
}

function dipartimento(s) {
  const m = decodifica(s).match(/\b(Dipartimento|Dip\.|Scuola di|Facolt[àa] di|Centro (?:interdipartimentale )?di)\s+([^–—;()\n]+?)(?=\s+[-–—]\s|\s*[,;()]|\s+(?:SSD|S\.S\.D|GSD|SC|per|presso|ai sensi|nell|sede|codice|cod\.|rif\.)\b|\s+\d{2}\/|$)/i);
  if (!m) return null;
  const d = (m[1].startsWith('Dip') ? 'Dipartimento ' : m[1] + ' ') + m[2].trim();
  return d.length > 140 ? null : d;
}

function referente(s) {
  const m = decodifica(s).match(/(?:responsabile scientific[oa]|resp\.? scient\.?|proponente|referente|tutor|supervisore|prof\.?(?:ssa)?|professor(?:essa)?)\s*:?\s+((?:[A-ZÀ-Ý][a-zà-ÿ']+\s+){1,2}[A-ZÀ-Ý][a-zà-ÿ']+)/);
  return m ? m[1].trim() : null;
}

// Costruisce un record uniforme. Tutte le fonti passano di qui.
function bando(r) {
  const base = r.titolo + ' ' + (r.extra || '');
  const ssd = r.ssd?.length ? r.ssd : settori(base);
  const a = ateneo(r.ente);
  return {
    id: r.id,
    fonte: r.fonte,
    titolo: frase(r.titolo),
    tipo: r.tipoCerto || tipo(r.titolo + ' ' + (r.extra || ''), r.tipo),
    ateneo: a.ateneo,
    regione: r.regione || a.regione,
    dipartimento: pulisciNome(r.dipartimento || dipartimento(base)),
    area: r.area || area(base, ssd),
    ssd,
    scadenza: r.scadenza,
    ora: r.ora || null,
    pubblicato: r.pubblicato || null,
    posti: r.posti || null,
    referente: r.referente || referente(base),
    contatto: r.contatto || null,
    descrizione: r.descrizione ? r.descrizione.slice(0, 700) : null,
    url: r.url,
    urlFonte: r.urlFonte || r.url,
  };
}

// ---------- Fonte 1: portale MUR (bandi.mur.gov.it) ----------
function parseListaMUR(html, percorso, tipoMUR) {
  const out = [];
  const blocchi = String(html).split(/<em class="aperto">/).slice(1);
  const base = percorso.split('.')[0];
  for (const b of blocchi) {
    const sc = b.match(/scade il (\d{2}\/\d{2}\/\d{4})(?:\s*-\s*alle ore\s*(\d{1,2}:\d{2}))?/);
    const ente = b.match(/<strong>([^<]+)<\/strong>/);
    const link = b.match(/href="(\/[^"]+\/id_(?:fellow|job)\/(\d+))"\s*>([\s\S]*?)<\/a>/);
    if (!sc || !ente || !link) continue;
    const fine = b.indexOf('</p>');
    const coda = testo(b.slice(b.indexOf(link[0]) + link[0].length, fine > 0 ? fine : undefined));
    const posti = coda.match(/Numero posti:\s*(\d+)/);
    out.push({
      id: `mur-${base}-${link[2]}`, fonte: 'MUR', tipoCerto: tipoMUR, ente: testo(ente[1]),
      titolo: testo(link[3]), scadenza: dataISO(sc[1]), ora: sc[2] || null,
      ssd: settori(coda), posti: posti ? +posti[1] : null,
      urlFonte: 'https://bandi.mur.gov.it' + link[1], url: 'https://bandi.mur.gov.it' + link[1],
    });
  }
  return out;
}

// Pagina di dettaglio MUR: righe "etichetta / valore". Prende il valore che segue l'etichetta.
function parseDettaglioMUR(html) {
  const righe = decodifica(String(html).replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<!--[\s\S]*?-->/g, '').replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]+>/g, '\n')).split('\n').map(x => x.replace(/\s+/g, ' ').trim()).filter(Boolean);
  const dopo = (...et) => { for (const e of et) { const i = righe.findIndex(r => r.toLowerCase().replace(/[\s:]+$/, '') === e.toLowerCase()); if (i >= 0 && righe[i + 1]) return righe[i + 1]; } return null; };
  const url = (dopo('Sito web del bando', 'Link al bando', 'Come candidarsi') || '').match(/https?:\/\/\S+/);
  const email = righe.join(' ').match(/[\w.+-]+@[\w-]+\.[\w.-]+/);
  const gsd = dopo('G.S.D.', 'G.S.D', 'Gruppo scientifico disciplinare');
  const desc = dopo('Descrizione sintetica in italiano', 'Descrizione del bando', 'Breve descrizione', 'Descrizione');
  return {
    url: url ? url[0] : null,
    contatto: email ? email[0] : null,
    pubblicato: dataISO(dopo('Data del bando', 'Data di pubblicazione', 'Data pubblicazione')),
    dipartimento: (dopo('Facoltà/Dipartimento/Laboratorio di ricerca', 'Dipartimento') || '').replace(/^-$/, '').replace(/^\p{Ll}/u, c => c.toUpperCase()) || null,
    referente: (dopo('Responsabile scientifico', 'Responsabile del progetto', 'Responsabile', 'Referente') || '').replace(/^-$/, '') || null,
    gsd: gsd && gsd !== '-' ? gsd : null,
    descrizione: desc && desc.length > 20 ? desc : null,
  };
}

async function fonteMUR(get, cache, opz) {
  const tutti = [];
  for (const [percorso, campo, tipoMUR] of MUR) {
    const html = await get(`https://bandi.mur.gov.it/${percorso}?azione=cerca&${campo}=2-3`);
    tutti.push(...parseListaMUR(html, percorso, tipoMUR));
  }
  // Dettagli: solo quelli mai visti. La cache vive tra un giro e l'altro.
  const nuovi = tutti.filter(b => !cache[b.id]).slice(0, opz.maxDettagli);
  await inParallelo(nuovi, 6, async b => {
    try { cache[b.id] = parseDettaglioMUR(await get(b.urlFonte)); } catch (e) { /* riprova al prossimo giro */ }
  });
  return tutti.map(b => {
    const d = cache[b.id];
    if (!d) return b;
    return { ...b, url: d.url || b.url, contatto: d.contatto, pubblicato: d.pubblicato, dipartimento: d.dipartimento || dipartimento(d.descrizione || ''), referente: d.referente || referente(d.descrizione || ''), descrizione: d.descrizione, extra: d.gsd || '' };
  });
}

// ---------- Fonte 2: PICA Cineca (pica.cineca.it/<ateneo>/bandi-attivi) ----------
function parsePICA(html, codice) {
  const out = [];
  const carte = String(html).split(/<a href="\//).slice(1);
  for (const c of carte) {
    if (!/class="card/.test(c.slice(0, 200)) || /class="card scaduto/.test(c.slice(0, 200))) continue;
    const href = c.slice(0, c.indexOf('"'));
    const titolo = c.match(/class="search_title">([\s\S]*?)<\/h1>/);
    const date = [...c.matchAll(/glyphicon-time"><\/i>\s*(\d{2}-\d{2}-\d{4})\s*(\d{1,2}:\d{2})?/g)];
    const cat = c.match(/glyphicon-th"[^>]*><\/i>\s*([^<]+)/);
    const desc = c.match(/default_call-desc">([\s\S]*?)<\/small>/);
    if (!titolo || !date.length) continue;
    const ultima = date[date.length - 1];
    const catN = norm(cat ? cat[1] : '');
    if (/consiglio|elezion|cda/.test(catN)) continue;
    out.push({
      id: `pica-${href.replace(/\/$/, '').replace(/\//g, '-')}`, fonte: 'PICA', ente: codice,
      titolo: testo(titolo[1]), extra: desc ? testo(desc[1]) : '', tipo: (PICA_TIPO.find(([re]) => re.test(catN)) || [])[1],
      scadenza: dataISO(ultima[1]), ora: ultima[2] || null, pubblicato: date.length > 1 ? dataISO(date[0][1]) : null,
      url: `https://pica.cineca.it/${href}`,
    });
  }
  return out;
}

async function fontePICA(get, opz) {
  const out = [];
  const errori = [];
  await inParallelo(opz.codiciPICA || PICA, 4, async codice => {
    try { out.push(...parsePICA(await get(`https://pica.cineca.it/${codice}/bandi-attivi`), codice)); } catch (e) { errori.push(codice + ': ' + e.message); }
  });
  if (out.length === 0 && errori.length) throw new Error('PICA non raggiungibile: ' + errori[0]);
  return out;
}

// ---------- Fonte 3: bandiuniversita.it (WordPress, bandi caricati a mano) ----------
async function fonteBandiUniversita(get, oggi) {
  const out = [];
  for (let p = 1; p <= 5; p++) {
    let lista = await get(`https://www.bandiuniversita.it/?rest_route=/wp/v2/posts&tags=8&per_page=100&page=${p}&_embed=wp:term`);
    if (typeof lista === 'string') { try { lista = JSON.parse(lista); } catch { break; } }
    if (!Array.isArray(lista) || !lista.length) break;
    for (const x of lista) {
      const scad = x.acf?.data_scadenza;
      if (!scad || scad.length !== 8) continue;
      const scadenza = `${scad.slice(0, 4)}-${scad.slice(4, 6)}-${scad.slice(6, 8)}`;
      if (scadenza < oggi) continue;
      const termini = (x._embedded?.['wp:term'] || []).flat();
      const t = tax => termini.filter(z => z.taxonomy === tax).map(z => decodifica(z.name));
      const link = String(x.content?.rendered || '').match(/href="([^"]+)"/);
      const titolo = testo(x.title?.rendered).replace(/\s*[–-]\s*Scad\.?.*$/i, '');
      const aree = t('aree_settori');
      const areaN = aree.map(a => a.match(/^Area (\d+)/i)).find(Boolean);
      const cat = norm(t('category')[0] || '');
      out.push({
        id: `bu-${x.id}`, fonte: 'bandiuniversita.it', ente: t('universita')[0] || titolo,
        titolo, tipo: /insegnament/.test(cat) ? 'Docenza a contratto' : /contratti di ricerca/.test(cat) ? 'Contratto di ricerca' : /borse/.test(cat) ? 'Borsa di ricerca' : 'Collaborazione',
        regione: (t('regione')[0] ? REGIONI.find(r => norm(t('regione')[0]).startsWith(norm(r).slice(0, 6))) : null) || null,
        area: areaN ? AREE[+areaN[1]] : null,
        ssd: settori(aree.join(' ') + ' ' + titolo),
        scadenza, pubblicato: (x.date || '').slice(0, 10),
        url: link ? decodifica(link[1]) : x.link, urlFonte: x.link,
      });
    }
    if (lista.length < 100) break;
  }
  return out;
}

// ---------- Orchestrazione ----------
async function inParallelo(lista, n, fn) {
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, lista.length) }, async () => { while (i < lista.length) await fn(lista[i++]); }));
}

function oggiRoma(d = new Date()) {
  return new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(d); // YYYY-MM-DD
}

// Stesso bando su due fonti (es. MUR e PICA): stesso ateneo, scadenza, tipo e settori. Tiene il più ricco.
// Stesso bando da più fonti: stesso ateneo, scadenza, tipo e SSD. Il primo resta, gli altri diventano altriLink.
// uguali: { id: id del gemello } per le coppie senza SSD che scraper/doppioni.js ha aperto e confermato uguali.
// Senza conferma due bandi restano entrambi: un doppione in più è meglio di un bando sparito.
function deduplica(lista, uguali = {}) {
  const visti = new Map();
  const tenuti = new Map();
  const out = [];
  for (const b of lista) {
    const k = b.ssd.length ? [b.ateneo, b.scadenza, b.tipo, b.ssd.slice().sort().join(',')].join('|') : null;
    let prima = k && visti.get(k);
    if (prima && prima.fonte === b.fonte) prima = null;
    if (!prima && uguali[b.id] && tenuti.get(uguali[b.id])?.fonte !== b.fonte) prima = tenuti.get(uguali[b.id]);
    if (prima) { prima.altriLink = [...(prima.altriLink || []), { fonte: b.fonte, url: b.url }, ...(b.altriLink || [])]; continue; }
    if (k && !visti.get(k)) visti.set(k, b);
    tenuti.set(b.id, b);
    out.push(b);
  }
  return out;
}

// Possibili doppioni da aprire: fonti diverse, stesso ateneo, scadenza e tipo, almeno uno senza SSD.
function candidati(lista) {
  const gruppi = new Map();
  for (const b of lista) { const k = [b.ateneo, b.scadenza, b.tipo].join('|'); gruppi.set(k, [...(gruppi.get(k) || []), b]); }
  const coppie = [];
  for (const g of gruppi.values()) for (let i = 0; i < g.length; i++) for (let j = i + 1; j < g.length; j++) {
    const [a, b] = [g[i], g[j]];
    if (a.fonte !== b.fonte && (!a.ssd.length || !b.ssd.length)) coppie.push([a, b]);
  }
  return coppie;
}

// Toglie i bandi scaduti: resta solo ciò che scade oggi o dopo (ora di Roma).
const soloAttivi = (lista, oggi = oggiRoma()) => lista.filter(b => b.scadenza && b.scadenza >= oggi);

// fonti: quali raccogliere. cache: oggetto persistente per i dettagli MUR.
async function raccogli(get, { fonti = ['MUR', 'bandiuniversita.it', 'PICA'], cache = {}, maxDettagli = 400, codiciPICA, albi = [] } = {}) {
  const oggi = oggiRoma();
  const stato = {};
  const grezzi = [];
  const lavori = { MUR: () => fonteMUR(get, cache, { maxDettagli }), PICA: () => fontePICA(get, { codiciPICA }), 'bandiuniversita.it': () => fonteBandiUniversita(get, oggi) };
  // Albi d'ateneo (scraper/albi/*.js): l'errore di un albo non ferma gli altri.
  lavori.Albi = async () => {
    // in parallelo tra atenei (siti diversi), così il giro resta sotto il timeout del nodo Code di n8n
    const parti = await Promise.all(albi.map(async a => {
      const t0 = Date.now();
      try { const r = await a.raccogli(get, oggi); stato['Albo ' + a.slug] = { ok: true, bandi: r.length, ms: Date.now() - t0 }; return r; }
      catch (e) { stato['Albo ' + a.slug] = { ok: false, errore: String(e.message || e).slice(0, 200) }; return []; }
    }));
    return parti.flat();
  };
  for (const f of fonti) {
    const t0 = Date.now();
    try { const r = await lavori[f](); grezzi.push(...r); stato[f] = { ok: true, bandi: r.length, ms: Date.now() - t0 }; }
    catch (e) { stato[f] = { ok: false, errore: String(e.message || e).slice(0, 200) }; }
  }
  const bandi = deduplica(soloAttivi(grezzi.map(bando), oggi)).sort((a, b) => a.scadenza.localeCompare(b.scadenza));
  return { aggiornato: new Date().toISOString(), oggi, fonti: stato, bandi };
}

if (typeof module !== 'undefined') module.exports = { decodifica, pulisciNome, raccogli, soloAttivi, oggiRoma, deduplica, candidati, bando, parseListaMUR, parseDettaglioMUR, parsePICA, ateneo, tipo, settori, area, dipartimento, referente, REGIONI, TIPI, AREE, PICA };
