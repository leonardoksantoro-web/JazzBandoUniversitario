// Albo Unibo: https://bandi.unibo.it/<categoria> (tab "Bandi aperti") — tutorato, insegnamento, formazione, collaborazioni e ricerca di tutto l'ateneo
registraAlbo({
  slug: 'unibo',
  ente: 'Università di Bologna',
  // categoria del portale → tipo (null = decide il classificatore a parole chiave)
  categorie: {
    'didattica/incarichi-tutorato': 'Tutorato',
    'didattica/incarichi-insegnamento': 'Docenza a contratto',
    'didattica/incarichi-formazione': null,
    'collaborazioni/incarichi': null,
    'ricerca/assegni-ricerca': 'Assegno di ricerca',
    'ricerca/borse-ricerca': 'Borsa di ricerca',
    'ricerca/borse-laureati': 'Borsa di ricerca',
    'ricerca/contratti-ricerca': 'Contratto di ricerca',
    'ricerca/incarichi-di-ricerca': 'Incarico di ricerca',
    'ricerca/incarichi-post-doc': 'Post-doc',
  },
  mesi: ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCharCode(parseInt(n, 16)))
      .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const out = [];
    let totale = 0;
    for (const [cat, tipo] of Object.entries(this.categorie)) {
      const urlFonte = 'https://bandi.unibo.it/' + cat;
      // il portale mostra 12 bandi per pagina e ignora b_size: si sfoglia con b_start finché c'è "Successivi"
      for (let start = 0; start < 600; start += 12) {
        if (out.length || start) await new Promise(r => setTimeout(r, 700)); // cortesia verso il server
        const html = await get(urlFonte + (start ? '?b_start:int=' + start : ''));
        if (!/Bandi aperti/.test(html)) throw new Error('Unibo: pagina senza tab "Bandi aperti": ' + urlFonte);
        const voci = html.split('<li class="">').slice(1);
        for (const v of voci) {
          const a = v.match(/<h3>\s*<a href="([^"]+)">([\s\S]*?)<\/a>/);
          const s = v.match(/Scadenza:\s*(\d{1,2})\s+([a-z]+)\s+(\d{4})(?:,\s*(\d{1,2}):(\d{2}))?/i);
          if (!a) continue;
          totale++;
          const m = s ? this.mesi.indexOf(s[2].toLowerCase()) + 1 : 0;
          if (!m) continue;
          const scadenza = `${s[3]}-${String(m).padStart(2, '0')}-${s[1].padStart(2, '0')}`;
          if (scadenza < oggi) continue;
          const r = {
            id: 'albo-unibo-' + a[1].replace(/^https:\/\/bandi\.unibo\.it\/s\//, '').replace(/[^a-z0-9/-]/gi, '').slice(0, 180),
            fonte: 'Albo Unibo', ente: this.ente,
            titolo: this.testo(a[2]), scadenza, url: a[1], urlFonte, extra: cat.split('/').pop().replace(/-/g, ' '),
          };
          if (s[4]) r.ora = s[4].padStart(2, '0') + ':' + s[5];
          if (tipo) r.tipoCerto = tipo;
          out.push(r);
        }
        if (!/class="next"/.test(html) || !voci.length) break;
      }
    }
    if (!totale) throw new Error('Unibo: nessun bando letto, struttura cambiata?');
    // lo stesso bando può stare in due categorie: tengo la prima
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
