// Albo PoliTo: polito.it borse di ricerca (tipo_borsa=R) + swas.polito.it/services/concorsi (collaborazioni esterne, avvisi di vacanza per incarichi didattici)
registraAlbo({
  slug: 'polito',
  ente: 'Politecnico di Torino',
  testo(s) {
    return String(s || '').replace(/<br\s*\/?>/gi, ' ').replace(/<[^>]*>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&#0?39;|&apos;|&rsquo;/g, "'")
      .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d)).replace(/&amp;/g, '&')
      // shortcut: swas.polito.it serve Latin-1 senza charset e get() decodifica UTF-8; si ricostruiscono a occhio le accentate (À/à a fine parola, è isolata, apostrofo in mezzo). Se servono testi esatti, decodificare i byte.
      .replace(/([A-Z])�/g, '$1À').replace(/([a-z])�(?=[\s.,;:)]|$)/g, '$1à').replace(/ � /g, ' è ').replace(/�/g, "'")
      .replace(/\s+/g, ' ').trim();
  },
  data(s) {
    const m = String(s).match(/\b(0[1-9]|[12]\d|3[01])[\/.](0[1-9]|1[0-2])[\/.](20\d{2})\b/);
    return m ? `${m[3]}-${m[2]}-${m[1]}` : null;
  },
  // righe delle tabelle "browse" di swas.polito.it: [{href, celle[]}]
  righe(html) {
    return String(html).split(/<tr class="h?rowbrowse"/).slice(1).map(r => ({
      href: ((r.match(/href="([^"]*)"/) || [])[1] || '').replace(/&amp;/g, '&'),
      celle: [...r.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => this.testo(m[1])).filter(c => !/^Cartelle e documenti totali/.test(c)),
    }));
  },
  dip(t) {
    const m = t.match(/(Dipartimento (?:Interateneo )?(?:di |dell')[^,(]+?)(?= per | - |,|\(|$)/i);
    return m ? m[1].trim() : undefined;
  },
  async raccogli(get, oggi) {
    const out = [];
    const SWAS = 'https://www.swas.polito.it';

    // 1) Borse di studio per la formazione alla ricerca: una pagina sola, con il periodo di candidatura
    const urlBorse = 'https://www.polito.it/didattica/servizi-e-vita-al-politecnico/diritto-allo-studio-e-contribuzione-studentesca/borse-di-studio-e-premi?tipo_borsa=R&tipo_laurea=&tipo_iscriz=';
    const blocchi = String(await get(urlBorse)).split('class="paragraph--accordion"').slice(1);
    if (blocchi.length === 0) throw new Error('Albo PoliTo: nessuna borsa di ricerca nella pagina, struttura cambiata?');
    for (const b of blocchi) {
      const id = (b.match(/id="accordion_bando_b(\d+)"/) || [])[1];
      const titolo = this.testo((b.match(/<button[^>]*>([\s\S]*?)<\/button>/) || [])[1]);
      const per = (b.match(/Periodo candidatura<\/strong>:\s*([^<]*)/) || [])[1] || '';
      const fine = per.match(/-\s*(\d{2}\/\d{2}\/\d{4})\s*(\d{2}:\d{2})?/);
      if (!id || !titolo || !fine) continue;
      const scadenza = this.data(fine[1]);
      if (scadenza < oggi) continue;
      const pdf = (b.match(/href="(https:\/\/didattica\.polito\.it[^"]*download_bando[^"]*)"/) || [])[1];
      out.push({
        id: `albo-polito-borsa-${id}`, fonte: 'Albo PoliTo', ente: this.ente, titolo, scadenza, ora: fine[2],
        pubblicato: this.data(per) || undefined,
        url: pdf ? pdf.replace(/&amp;/g, '&') : urlBorse, urlFonte: urlBorse,
        dipartimento: this.testo((b.match(/Dipartimento<\/strong>:\s*([^<(]*)/) || [])[1]) || undefined,
        extra: this.testo((b.match(/<div class="pol-headline--body">\s*<p>([\s\S]*?)<\/p>/) || [])[1]).slice(0, 600),
        tipoCerto: 'Borsa di ricerca',
      });
    }

    // 2) Collaborazioni esterne: l'elenco non ha scadenze, sono nella cartella di ogni procedura. Si aprono solo le 15 più recenti (id crescenti).
    const urlColl = SWAS + '/services/concorsi/collaborazioni.asp';
    const coll = this.righe(await get(urlColl)).filter(r => /id_documento_padre=\d+/.test(r.href));
    if (coll.length === 0) throw new Error('Albo PoliTo: elenco collaborazioni vuoto, struttura cambiata?');
    const recenti = coll.map(r => ({ ...r, n: +r.href.match(/id_documento_padre=(\d+)/)[1] })).sort((a, b) => b.n - a.n).slice(0, 15);
    for (const r of recenti) {
      const docs = this.righe(await get(SWAS + r.href));
      const sc = docs.map(d => d.celle.map(c => this.data(c)).find(Boolean)).find(Boolean);
      if (!sc || sc < oggi) continue;
      const avviso = docs.find(d => /avviso|bando/i.test(d.celle.join(' ')) && /download_doc/.test(d.href));
      const titolo = r.celle.filter(Boolean).slice(-1)[0];
      out.push({
        id: `albo-polito-coll-${r.n}`, fonte: 'Albo PoliTo', ente: this.ente,
        titolo: `${r.celle.filter(Boolean)[0]} - ${titolo}`, scadenza: sc,
        url: SWAS + (avviso ? avviso.href : r.href), urlFonte: urlColl,
        dipartimento: this.dip(titolo), extra: 'Collaborazioni esterne, incarico di lavoro autonomo', tipoCerto: 'Collaborazione',
      });
    }

    // 3) Incarichi didattici: cartelle "Avvisi di vacanza" e "Avvisi annuali" (albo docenti), si apre la sottocartella dell'a.a. più recente
    for (const radice of [137190, 137186]) {
      const urlRadice = `${SWAS}/services/concorsi/incdid.asp?id_documento_padre=${radice}`;
      const anni = this.righe(await get(urlRadice)).map(r => +(r.href.match(/id_documento_padre=(\d+)/) || [])[1]).filter(Boolean);
      if (anni.length === 0) throw new Error('Albo PoliTo: cartella incarichi didattici vuota ' + radice);
      const urlAnno = `${SWAS}/services/concorsi/incdid.asp?id_documento_padre=${Math.max(...anni)}`;
      for (const r of this.righe(await get(urlAnno))) {
        // colonne: Cod/Descrizione | scadenza | note | STATO
        const [desc, data, note = '', stato = ''] = r.celle.filter(Boolean);
        const scadenza = this.data(data || '');
        if (!scadenza || scadenza < oggi || /SCADUTO|esiti|graduatori/i.test(stato + ' ' + desc.slice(0, 30))) continue;
        out.push({
          id: `albo-polito-did-${(r.href.match(/(?:padre|id)=(\d+)/) || [])[1]}`, fonte: 'Albo PoliTo', ente: this.ente,
          titolo: desc, scadenza, ora: (note.match(/ore (\d{1,2}[:.]\d{2})/) || [])[1]?.replace('.', ':').padStart(5, '0'),
          url: SWAS + r.href, urlFonte: urlRadice, dipartimento: this.dip(desc),
          extra: 'Incarichi didattici, docenza esterna. ' + note, tipoCerto: 'Docenza a contratto',
        });
      }
    }
    return out;
  },
});
