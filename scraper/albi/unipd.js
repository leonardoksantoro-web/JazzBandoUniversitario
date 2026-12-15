// Albo Unipd: https://protocollo.unipd.it/albo/viewer (Albo ufficiale Titulus, una pagina) — bandi e avvisi di ateneo e dipartimenti: didattica, tutorato, borse, incarichi
registraAlbo({
  slug: 'unipd',
  ente: 'Università di Padova',
  // tengo solo gli atti che aprono una selezione...
  siBando: /^(bando|avviso (di|per|pubblico)|procedur[ae] (selettiv|valutativ|comparativ)|selezione|borsa|concorso|indizione|call for|a\.a\. \d{4}\/\d{2} - )/i,
  // ...e scarto quelli che la accompagnano: commissioni, verbali, esiti, calendari, rettifiche
  noBando: /commission|verbal|esit[oi]\b|graduatori|calendario|comunicazione (calendario|modifica|sed|esit|ammess)|conclusione|approvazione|nomina|rettific|modific|revoca|annullament|sorteggio|verifica regolarit|ammessi|indagine di mercato|\belezion|proroga/i,
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n))
      .replace(/&([aeiou])(grave|acute);/gi, (_, v, k) => v.normalize() + (k === 'grave' ? '\u0300' : '\u0301')).normalize('NFC')
      .replace(/&rsquo;|&lsquo;|&apos;/g, "'").replace(/&ldquo;|&rdquo;|&quot;/g, '"').replace(/&ndash;|&mdash;/g, '-').replace(/&nbsp;/g, ' ')
      .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&[a-z]+;/g, ' ').replace(/\s+/g, ' ').trim();
  },
  iso: d => (d.match(/(\d{2})\/(\d{2})\/(\d{4})/) || []).slice(1).reverse().join('-'),
  async raccogli(get, oggi) {
    const urlFonte = 'https://protocollo.unipd.it/albo/viewer';
    const html = await get(urlFonte);
    const righe = html.split('<tr>').slice(2);
    if (righe.length < 20 || !/Fine pubblicazione/.test(html)) throw new Error('Unipd: albo vuoto o struttura cambiata');
    const out = [];
    for (const riga of righe) {
      // colonne: numero | data registrazione | richiedente | oggetto | inizio | fine | tipologia
      const c = riga.split('</td>').map(x => this.testo(x));
      const href = riga.match(/href="(viewer\?view=files[^"]+)"/);
      if (c.length < 7 || !href || !/^(Bandi|Avvisi)/.test(c[6])) continue;
      // l'oggetto a volte si porta dietro i nomi degli allegati: li tolgo
      const titolo = c[3].replace(/\s+\S+\.(pdf|docx?|odt|zip)\b.*$/i, '').trim();
      if (!this.siBando.test(titolo) || this.noBando.test(titolo)) continue;
      // shortcut: la scadenza è la "fine pubblicazione" dell'albo, che per i bandi Unipd coincide col termine delle domande (verificato a campione sui PDF); l'ora sta solo nel PDF
      const scadenza = this.iso(c[5]);
      if (!scadenza || scadenza < oggi) continue;
      const dip = c[2].replace(/^Universit\S* degli Studi di Padova\s*-\s*/i, '').replace(/\s+-\s+[A-Z][A-Za-z]{1,10}$/, '');
      const r = {
        id: 'albo-unipd-' + (href[1].match(/files%2F(\d+)/) || [, c[0]])[1],
        fonte: 'Albo Unipd', ente: this.ente,
        titolo, scadenza, pubblicato: this.iso(c[4]) || undefined,
        url: 'https://protocollo.unipd.it/albo/' + href[1], urlFonte, extra: c[6],
      };
      if (/^(Dipartimento|Centro|Scuola)/i.test(dip)) r.dipartimento = dip;
      out.push(r);
    }
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
