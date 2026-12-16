// Albi d'ateneo in Python con Scrapling (scraper/albi-py/): girano solo sul PC, via uv.
// Restituisce { fonti, bandi } con i bandi grezzi, da normalizzare con core.bando() come quelli degli albi JS.
const path = require('path');
const { spawnSync } = require('child_process');

function albiPython(slugs = []) {
  const r = spawnSync('uv', ['run', '--no-project', '--quiet', '--with', 'scrapling[fetchers]', '--with', 'tzdata', '--with', 'pymupdf', '--with', 'rapidocr-onnxruntime', 'python', path.join(__dirname, 'albi-py', 'run.py'), ...slugs],
    { maxBuffer: 200e6, timeout: 30 * 60000, env: { ...process.env, PYTHONIOENCODING: 'utf-8' } });
  if (r.error || r.status !== 0) throw new Error('albi Python non riusciti: ' + (r.error?.message || r.stderr?.toString() || '').slice(-400));
  const righe = r.stdout.toString('utf8').trim().split('\n');
  return JSON.parse(righe[righe.length - 1]);
}

module.exports = { albiPython };
