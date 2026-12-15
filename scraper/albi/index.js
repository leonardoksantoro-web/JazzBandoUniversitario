// Carica tutti gli albi d'ateneo (scraper/albi/<slug>.js).
// Ogni file chiama registraAlbo({...}) e non usa require: così build-workflow.js può incollarli nel nodo Code di n8n.
const fs = require('fs');
const path = require('path');
const ALBI = [];
globalThis.registraAlbo = a => ALBI.push(a);
for (const f of fs.readdirSync(__dirname).sort()) if (/^[a-z0-9-]+\.js$/.test(f) && f !== 'index.js') require(path.join(__dirname, f));
module.exports = { ALBI };
