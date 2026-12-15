"""Albi d'ateneo in Python con Scrapling: girano solo sul PC (non in n8n) e arrivano a n8n con `aggiorna.js --invia`.

Uso:  uv run --no-project --with "scrapling[fetchers]" --with tzdata python scraper/albi-py/run.py [slug ...]
Ogni <slug>.py in questa cartella definisce:
    SLUG = 'unina2'                 # minuscole, cifre e trattini; diverso dagli albi JS in scraper/albi/
    ENTE = 'Università della Campania Luigi Vanvitelli'   # nome come in core.js ATENEI
    def raccogli(oggi: str) -> list[dict]   # oggi = 'YYYY-MM-DD' (ora di Roma)
Ogni dict è un bando grezzo, gli stessi campi degli albi JS:
    id 'albo-<SLUG>-<id stabile>', fonte 'Albo <Nome breve>', ente ENTE, titolo, scadenza 'YYYY-MM-DD',
    url 'https://...', facoltativi: pubblicato, urlFonte, dipartimento, extra (testo breve utile al tipo).
Solo bandi aperti (scadenza >= oggi). Un errore deve alzare un'eccezione: lo stato lo registra e gli altri albi proseguono.
Stampa su stdout UNA riga JSON: {"fonti": {"Albo <slug>": {...}}, "bandi": [...]}.
"""
import importlib.util, json, pathlib, sys, time, datetime
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

QUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(QUI))


def carica(f):
    spec = importlib.util.spec_from_file_location(f.stem, f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def uno(f, oggi):
    t0 = time.time()
    try:
        m = carica(f)
        r = m.raccogli(oggi)
        return m.SLUG, {"ok": True, "bandi": len(r), "ms": int((time.time() - t0) * 1000)}, r
    except Exception as e:
        return f.stem, {"ok": False, "errore": f"{type(e).__name__}: {e}"[:200]}, []


def main():
    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date().isoformat()
    scelti = set(sys.argv[1:])
    files = [f for f in sorted(QUI.glob("*.py")) if f.stem != "run" and not f.stem.startswith("_") and (not scelti or f.stem in scelti)]
    fonti, bandi = {}, []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for slug, stato, r in ex.map(lambda f: uno(f, oggi), files):
            fonti["Albo " + slug] = stato
            bandi += r
    print(json.dumps({"fonti": fonti, "bandi": bandi}, ensure_ascii=False))


if __name__ == "__main__":
    main()
