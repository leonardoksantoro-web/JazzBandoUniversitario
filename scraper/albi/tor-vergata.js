// Albo Tor Vergata: https://web.uniroma2.it/it/percorso/ufficio_concorsi/sezione/{altre_procedure_selettive,borse_di_studio} — incarichi di lavoro autonomo e borse di studio post-laurea di tutti i dipartimenti
registraAlbo({
  slug: 'tor-vergata',
  ente: 'Università di Roma Tor Vergata',
  mesi: ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCharCode(parseInt(n, 16)))
      .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  },
  // "24 dicembre 2026" → "2026-12-24"
  data(s) {
    const m = s && s.match(/(\d{1,2})\s+([a-z]+)\s+(\d{4})/i);
    const mese = m ? this.mesi.indexOf(m[2].toLowerCase()) + 1 : 0;
    return mese ? `${m[3]}-${String(mese).padStart(2, '0')}-${m[1].padStart(2, '0')}` : null;
  },
  dip(t) {
    const m = t.match(/\b((?:Dipartimento|Centro|Scuola) (?:di |del |della |dell')?[^–(.]+?)(?= dell'Universit| - |\s*[–(.]|$)/);
    return m ? m[1].trim() : undefined;
  },
  async raccogli(get, oggi) {
    const base = 'https://web.uniroma2.it/it/percorso/ufficio_concorsi/sezione/';
    const out = [];
    let totale = 0;
    // le tabelle sono complete in una sola pagina (filtri e paginazione sono lato browser)
    const righe = html => html.split('<tr>').slice(1).map(r => ({
      celle: [...r.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => m[1]),
      url: (r.match(/href='(https:\/\/web\.uniroma2\.it\/it\/contenuto\/[^']+)'/) || [])[1],
    })).filter(r => r.url && r.celle.length >= 3);

    // 1) incarichi di lavoro autonomo: colonne data, titolo, data inizio, data scadenza (gg/mm/aaaa), descrizione
    const urlInc = base + 'altre_procedure_selettive';
    for (const r of righe(await get(urlInc))) {
      totale++;
      const [, titoloH, inizio, fine, desc] = r.celle.map(c => this.testo(c));
      const sc = (fine || '').match(/(\d{2})\/(\d{2})\/(\d{4})/);
      if (!sc) continue;
      const scadenza = `${sc[3]}-${sc[2]}-${sc[1]}`;
      if (scadenza < oggi || /\b(esit[oi]|graduatori|rettific)/i.test(titoloH)) continue;
      const pub = (inizio || '').match(/(\d{2})\/(\d{2})\/(\d{4})/);
      out.push({
        id: 'albo-tor-vergata-' + r.url.split('/').pop().slice(-80), fonte: 'Albo Tor Vergata', ente: this.ente,
        titolo: titoloH, scadenza, pubblicato: pub ? `${pub[3]}-${pub[2]}-${pub[1]}` : undefined,
        url: r.url, urlFonte: urlInc, dipartimento: this.dip(titoloH), extra: 'incarico di lavoro autonomo ' + (desc || ''),
      });
    }

    await new Promise(r => setTimeout(r, 1000)); // cortesia verso il server
    // 2) borse di studio post-laurea: colonne data, titolo, descrizione con "Pubblicato il ... - Scadenza bando 24 dicembre 2026"
    const urlBorse = base + 'borse_di_studio';
    for (const r of righe(await get(urlBorse))) {
      totale++;
      const titolo = this.testo(r.celle[1]).replace(/^elezione/, 'Selezione'); // refuso ricorrente sul sito
      const desc = this.testo(r.celle[2]);
      const scadenza = this.data((desc.match(/Scadenza(?: bando)?:?\s*(.+)$/i) || [])[1]);
      if (!scadenza || scadenza < oggi || /\b(esit[oi]|graduatori|rettific)/i.test(titolo)) continue;
      out.push({
        id: 'albo-tor-vergata-' + r.url.split('/').pop().slice(-80), fonte: 'Albo Tor Vergata', ente: this.ente,
        titolo, scadenza, pubblicato: this.data((desc.match(/Pubblicato il\s*(.+?)\s*-/i) || [])[1]) || undefined,
        url: r.url, urlFonte: urlBorse, dipartimento: this.dip(titolo), extra: desc, tipoCerto: 'Borsa di ricerca',
      });
    }
    if (!totale) throw new Error('Tor Vergata: nessun bando letto, struttura cambiata?');
    return out;
  },
});
