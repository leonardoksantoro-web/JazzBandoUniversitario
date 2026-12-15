// Albo Unimi: https://www.unimi.it/it/ateneo/lavora-con-noi/tutti-i-concorsi — elenco unico (Drupal, ordinato per scadenza decrescente) di contratti di insegnamento, didattica integrativa, borse, incarichi, collaborazioni
registraAlbo({
  slug: 'unimi',
  ente: 'Università di Milano',
  // il percorso della pagina del bando dice la categoria
  tipi: [
    [/\/(contratti-di-insegnamento|affidamenti)\//, 'Docenza a contratto'],
    [/\/didattica-integrativa-art-45\//, 'Didattica integrativa'],
    [/\/bandi-borse\/|\/borse-di-studio/, 'Borsa di ricerca'],
    [/\/incarichi-di-ricerca\//, 'Incarico di ricerca'],
    [/\/consulenze-e-collaborazioni\//, 'Collaborazione'],
    [/\/(reclutamento-personale-tecnico-amministrativo|mobilita-esterna)\//, 'Personale tecnico-amministrativo'],
    [/\/procedure-chiamata-professori\//, 'Professore'],
    [/\/selezioni-ricercatori\/(n-\d+-)?contratt[oi]-di-ricerca/, 'Contratto di ricerca'],
    [/\/selezioni-ricercatori\/incarico-post-doc/, 'Post-doc'],
    [/\/selezioni-ricercatori\/ricercatore/, 'Ricercatore (RTT/RTD)'],
  ],
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#0*39;|&apos;/g, "'").replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n))
      .replace(/&quot;/g, '"').replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const urlFonte = 'https://www.unimi.it/it/ateneo/lavora-con-noi/tutti-i-concorsi';
    const out = [];
    // l'elenco include anche i bandi chiusi con procedura in corso, in coda perché ordinato per scadenza: mi fermo alla prima pagina tutta scaduta
    for (let pagina = 0; pagina < 30; pagina++) {
      if (pagina) await new Promise(r => setTimeout(r, 700)); // cortesia verso il server
      const html = await get(urlFonte + (pagina ? '?page=' + pagina : ''));
      const voci = html.split('class="views-row"').slice(1);
      if (!voci.length) {
        if (!pagina) throw new Error('Unimi: nessun bando in elenco, struttura cambiata?');
        break;
      }
      let aperti = 0;
      for (const v of voci) {
        const a = v.match(/blu-title">\s*<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/);
        const s = v.match(/Scadenza<\/div>[\s\S]*?(\d{2})\/(\d{2})\/(\d{4})(?:\s+ore\s+(\d{1,2})[:.](\d{2}))?/);
        if (!a || !s) continue;
        const scadenza = `${s[3]}-${s[2]}-${s[1]}`;
        if (scadenza < oggi) continue;
        aperti++;
        const url = 'https://www.unimi.it' + a[1];
        const dip = v.match(/field--name-field-rel-uo[\s\S]*?<a [^>]*>([^<]+)<\/a>/);
        // area e settore (SSD/GSD) quando ci sono: servono al classificatore
        const campi = this.testo((v.split('field--name-field-rel-uo')[1] || '').split('bs-region--top-right')[0].replace(/<[^>]*$/, '').replace(/^[^>]*>[\s\S]*?<\/div>/, '').replace(/^[^<]*/, ''));
        const r = {
          // gli slug Drupal contengono '/' (date) e si somigliano tra bandi diversi: uso un hash dell'intero percorso
          id: 'albo-unimi-' + [...a[1]].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7).toString(36),
          fonte: 'Albo Unimi', ente: this.ente,
          titolo: this.testo(a[2]).replace(/^-\s*/, ''), scadenza, url, urlFonte,
          extra: campi || undefined,
        };
        if (s[4]) r.ora = s[4].padStart(2, '0') + ':' + s[5];
        if (dip) r.dipartimento = this.testo(dip[1]);
        const pub = r.titolo.match(/Pubblicato il (\d{2})\/(\d{2})\/(\d{4})/i);
        if (pub) r.pubblicato = `${pub[3]}-${pub[2]}-${pub[1]}`;
        const t = this.tipi.find(([re]) => re.test(a[1]));
        if (t) r.tipoCerto = t[1];
        out.push(r);
      }
      if (!aperti) break;
    }
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
