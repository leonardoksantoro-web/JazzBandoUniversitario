// Albo Polimi: https://www.protocollo.polimi.it/albo/viewer?view=html (Albo ufficiale Titulus, una pagina) — supporto alla didattica, collaborazioni, incarichi di ricerca, post-doc, borse di ateneo e dipartimenti
registraAlbo({
  slug: 'polimi',
  ente: 'Politecnico di Milano',
  // tengo gli atti che aprono una selezione (a Polimi il bando spesso inizia con "D.D." o con la sigla del dipartimento)...
  siBando: /\b(bando|selezione pubblica|avviso (di|per|pubblico)|procedura (selettiva|valutativa|di valutazione comparativa)|call for)\b/i,
  // ...e scarto quelli che la accompagnano (commissioni, esiti, rettifiche) e le convenzioni commerciali per la comunità
  noBando: /commission|verbal|esit[oi]\b|graduatori|calendario|approvazione|nomina|rettific|errata corrige|modific|revoca|annullament|sorteggio|ammessi|indagine di mercato|\belezion|proroga|manifestazion|prezzo agevolato|acquist|erogazione di/i,
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n))
      .replace(/&([aeiou])(grave|acute);/gi, (_, v, k) => v.normalize() + (k === 'grave' ? '̀' : '́')).normalize('NFC')
      .replace(/&rsquo;|&lsquo;|&apos;/g, "'").replace(/&ldquo;|&rdquo;|&quot;/g, '"').replace(/&ndash;|&mdash;/g, '-').replace(/&nbsp;/g, ' ')
      .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&[a-z]+;/g, ' ').replace(/\s+/g, ' ').trim();
  },
  iso: d => (d.match(/(\d{2})\/(\d{2})\/(\d{4})/) || []).slice(1).reverse().join('-'),
  async raccogli(get, oggi) {
    const base = 'https://www.protocollo.polimi.it/albo/';
    const urlFonte = base + 'viewer?view=html';
    const html = await get(urlFonte);
    const righe = html.split('<tr>').slice(2);
    if (righe.length < 20 || !/Fine pubblicazione/.test(html)) throw new Error('Polimi: albo vuoto o struttura cambiata');
    const out = [];
    for (const riga of righe) {
      // colonne: numero | data registrazione | richiedente | oggetto | inizio | fine | tipologia
      const c = riga.split('</td>').map(x => this.testo(x));
      const href = riga.match(/href="(viewer\?view=files[^"]+)"/);
      if (c.length < 7 || !href || !/^(Bandi|Avvisi)/.test(c[6])) continue;
      const titolo = c[3].replace(/\s+\S+\.(pdf|docx?|odt|zip)\b.*$/i, '').trim();
      if (!this.siBando.test(titolo) || this.noBando.test(titolo)) continue;
      // shortcut: la scadenza è la "fine pubblicazione" dell'albo, che per i bandi Polimi coincide col termine delle domande (verificato a campione sui PDF); l'ora sta solo nel PDF
      const scadenza = this.iso(c[5]);
      if (!scadenza || scadenza < oggi) continue;
      const richiedente = c[2].replace(/^Politecnico di Milano\s*-\s*/i, '');
      const dip = richiedente.match(/Dipartimento [^-]+/);
      const r = {
        id: 'albo-polimi-' + (href[1].match(/files%2F(\d+)/) || [, c[0]])[1],
        fonte: 'Albo Polimi', ente: this.ente,
        titolo, scadenza, pubblicato: this.iso(c[4]) || undefined,
        url: base + href[1], urlFonte,
        extra: richiedente, // es. "DEIB 4 CONTRATTI DIDATTICA INTEGRATIVA": aiuta il classificatore
      };
      if (dip) r.dipartimento = dip[0].trim();
      // "supporto alla didattica" è il nome Polimi della didattica integrativa (esercitazioni, laboratori): il classificatore a parole chiave non lo riconosce
      if (/supporto (aggiuntivo )?alla didattica/i.test(titolo)) r.tipoCerto = 'Didattica integrativa';
      out.push(r);
    }
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
