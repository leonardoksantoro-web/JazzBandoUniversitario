// Albo Unimib: pagine "posizioni aperte" di https://www.unimib.it/concorsi — tutorato, docenti a contratto, borse, assegni, incarichi, collaborazioni, supervisione tirocinio, master
registraAlbo({
  slug: 'unimib',
  ente: 'Università di Milano-Bicocca',
  // pagina "posizioni aperte" di ogni categoria → tipo (null = decide il classificatore)
  pagine: {
    'concorsi/collaborazioni-per-la-ricerca-e-di-supporto-alla-didattica/incarichi-di-tutorato/incarichi-di-tutorato-posizioni-aperte': 'Tutorato',
    'concorsi/docenti-a-contratto/docenti-a-contratto-posizioni-aperte': 'Docenza a contratto',
    'concorsi/collaborazioni-per-la-ricerca-e-di-supporto-alla-didattica/borse-di-ricerca/borse-ricerca-posizioni-aperte': 'Borsa di ricerca',
    'concorsi/collaborazioni-per-la-ricerca-e-di-supporto-alla-didattica/assegni-di-ricerca/assegni-ricerca-posizioni-aperte': 'Assegno di ricerca',
    'lavora-noi/collaborazioni-ricerca-e-supporto-alla-didattica/incarichi-ricerca/incarichi-ricerca-posizioni-aperte': 'Incarico di ricerca',
    'concorsi/collaborazioni-per-la-ricerca-e-di-supporto-alla-didattica/collaborazioni-esterne/collaborazioni-esterne-posizioni-aperte': 'Collaborazione',
    'concorsi/collaborazioni-per-la-ricerca-e-di-supporto-alla-didattica/incarichi-di-supervisione-del-tirocinio/incarichi-di-supervisione-del-tirocinio-posizioni-aperte': null,
    'didattica/master-e-formazione-permanente/master-e-formazione-permanente-posizioni-aperte': null,
    'lavora-noi/incarichi-post-doc/incarichi-post-doc-posizioni-aperte': 'Post-doc',
    'lavora-noi/contratti-ricerca/contratti-ricerca-posizioni-aperte': 'Contratto di ricerca',
  },
  mesi: ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
  data(s) {
    const m = (s || '').match(/(\d{1,2})\s+([a-zà-ù]+)\s+(\d{4})/i);
    const n = m ? this.mesi.indexOf(m[2].toLowerCase()) + 1 : 0;
    return n ? `${m[3]}-${String(n).padStart(2, '0')}-${m[1].padStart(2, '0')}` : null;
  },
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#0*39;|&apos;/g, "'").replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n))
      .replace(/&quot;/g, '"').replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const out = [];
    let pagineLette = 0;
    for (const [percorso, tipo] of Object.entries(this.pagine)) {
      const urlFonte = 'https://www.unimib.it/' + percorso;
      for (let p = 0; p < 20; p++) {
        if (pagineLette++) await new Promise(r => setTimeout(r, 700)); // cortesia verso il server
        const html = await get(urlFonte + (p ? '?page=' + p : ''));
        if (!/posizioni aperte/i.test(html)) throw new Error('Unimib: pagina inattesa ' + urlFonte);
        for (const v of html.split('class="views-row"').slice(1)) {
          const a = v.match(/node__title">\s*<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/);
          const corpo = v.match(/field--name-body[^>]*>([\s\S]*?)<\/div>/);
          const scad = v.match(/field-data-scadenza-bando[\s\S]*?field__item">([^<]+)</);
          const pub = v.match(/field-data-pubblicazione-bando[\s\S]*?field__item">([^<]+)</);
          if (!a) continue;
          const scadenza = this.data(scad && scad[1]);
          if (!scadenza || scadenza < oggi) continue;
          const codice = this.testo(a[2]);
          const desc = corpo ? this.testo(corpo[1]) : '';
          const dip = desc.match(/DIPARTIMENTO DI [^-–,]+?(?= DI QUESTO ATENEO| -|$)/i);
          const r = {
            id: 'albo-unimib-' + a[1].split('/').pop(),
            fonte: 'Albo Unimib', ente: this.ente,
            // il titolo pubblicato è solo il codice: ci aggiungo l'oggetto del bando
            titolo: (codice + (desc ? ' - ' + desc : '')).slice(0, 400),
            scadenza, pubblicato: this.data(pub && pub[1]) || undefined,
            url: 'https://www.unimib.it' + a[1], urlFonte,
          };
          if (dip) r.dipartimento = 'Dipartimento ' + dip[0].trim().toLowerCase().slice(13); // nel testo è tutto maiuscolo
          if (tipo) r.tipoCerto = tipo;
          out.push(r);
        }
        if (!/pager__item--next/.test(html)) break;
      }
    }
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
