// Albo Unito: pubblicazioni.unito.it (visualizzaperweb.php) — incarichi di insegnamento e didattica integrativa, professori a contratto, collaborazioni, borse di studio, PTA a tempo determinato
registraAlbo({
  slug: 'unito',
  ente: 'Università di Torino',
  // tipo = categoria di pubblicazioni.unito.it; corpo = i criteri del form con "solo bandi attivi"
  categorie: [
    { tipo: 35, corpo: 'criterio1=all&criterio2=A', nome: 'Incarichi di insegnamento' },
    { tipo: 2, corpo: 'criterio1=all&criterio2=A', nome: 'Professori a contratto', tipoCerto: 'Docenza a contratto' },
    { tipo: 12, corpo: 'criterio47=all&criterio2=A', nome: 'Incarichi professionali e collaborazioni', tipoCerto: 'Collaborazione' },
    { tipo: 25, corpo: 'C7=all&criterio35=A&criterio46=all', nome: 'Borse di studio' },
    { tipo: 4, corpo: 'criterio4=all&criterio5=all&criterio6=A', nome: 'Personale tecnico-amministrativo a tempo determinato', tipoCerto: 'Personale tecnico-amministrativo' },
  ],
  testo(s) {
    return String(s || '').replace(/<[^>]*>/g, ' ').replace(/&#13;/g, ' ').replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&#0?39;|&apos;/g, "'")
      .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16))).replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d))
      .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ').trim();
  },
  data(s) {
    const m = String(s).match(/(\d{2})\/(\d{2})\/(\d{4})/);
    return m ? `${m[3]}-${m[2]}-${m[1]}` : null;
  },
  hash(s) {
    let h = 0;
    for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0;
    return (h >>> 0).toString(36);
  },
  async raccogli(get, oggi) {
    const out = [];
    let tabelle = 0;
    for (const c of this.categorie) {
      const urlFonte = `https://pubblicazioni.unito.it/selezionaricercawebtipo.php?tipo=${c.tipo}&p=y`;
      const html = String(await get('https://pubblicazioni.unito.it/visualizzaperweb.php', {
        method: 'POST', body: `p=y&tipo=${c.tipo}&${c.corpo}&B1=Ricerca`, headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      }));
      if (!/<main/.test(html)) throw new Error('Albo Unito: pagina inattesa per tipo ' + c.tipo);
      const tab = html.match(/<table[^>]*datatable[\s\S]*?<\/table>/);
      if (!tab) continue; // nessun bando attivo in questa categoria: la pagina non disegna la tabella
      tabelle++;
      const th = [...tab[0].matchAll(/<th>([\s\S]*?)<\/th>/g)].map(x => this.testo(x[1]));
      const col = re => th.findIndex(h => re.test(h));
      const iTit = col(/^(Concorso|Descrizione|Premio|Borsa)/i), iSc = col(/^Scad/i), iPub = col(/^Affiss/i);
      const iDip = col(/^(Struttura|Sede|Proponente)/i), iBando = col(/^Bando/i), iNote = col(/^Note/i), iProg = col(/^Progetto/i);
      if (iTit < 0 || iSc < 0) throw new Error('Albo Unito: colonne cambiate per tipo ' + c.tipo + ': ' + th.join('|'));
      for (const riga of tab[0].split(/<tr>/).slice(2)) {
        const td = [...riga.matchAll(/<td>([\s\S]*?)<\/td>|<td\/>/g)].map(x => x[1] || '');
        const titolo = this.testo(td[iTit]);
        let scadenza = this.data(td[iSc]);
        let pubblicato = iPub >= 0 ? this.data(td[iPub]) : null;
        // l'albo ha refusi sull'anno (affisso nel futuro): se la pubblicazione è dopo oggi, togli un anno a entrambe le date
        if (pubblicato && pubblicato > oggi) { const meno = d => (+d.slice(0, 4) - 1) + d.slice(4); pubblicato = meno(pubblicato); scadenza = scadenza && meno(scadenza); }
        if (!titolo || !scadenza || scadenza < oggi) continue;
        if (/^(esito|graduatoria|rettifica)\b/i.test(titolo)) continue;
        const pdf = (td[iBando] || '').match(/href="(https?:[^"]+)"/);
        const url = pdf ? pdf[1].replace(/&amp;/g, '&') : urlFonte;
        let tipoCerto = c.tipoCerto;
        if (c.tipo === 4 && /tecnologo/i.test(titolo)) tipoCerto = 'Tecnologo';
        if (c.tipo === 35) tipoCerto = /didattica integrativa/i.test(titolo) ? 'Didattica integrativa' : 'Docenza a contratto';
        const dip = iDip >= 0 ? this.testo(td[iDip]) : '';
        out.push({
          id: `albo-unito-${c.tipo}-${this.hash(url + '|' + titolo + '|' + scadenza)}`,
          fonte: 'Albo Unito', ente: this.ente, titolo, scadenza,
          pubblicato: pubblicato || undefined,
          url, urlFonte,
          dipartimento: /^(Dipartimento|Scuola|Centro)/i.test(dip) ? dip : undefined,
          extra: [c.nome, iProg >= 0 ? this.testo(td[iProg]) : '', iNote >= 0 ? this.testo(td[iNote]) : ''].filter(Boolean).join(' · '),
          tipoCerto,
        });
      }
    }
    if (!tabelle) throw new Error('Albo Unito: nessuna tabella in nessuna categoria, struttura cambiata?');
    return out;
  },
});
