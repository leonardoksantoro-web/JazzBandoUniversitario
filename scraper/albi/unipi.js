// Albo Unipi: alboufficiale.unipi.it/wp-json/wp/v2/posts (WordPress REST) — selezioni e reclutamento, incarichi e collaborazioni, borse, selezioni per studenti (tutor)
registraAlbo({
  slug: 'unipi',
  ente: 'Università di Pisa',
  // categorie WordPress dell'albo: 12 procedure selettive e reclutamento, 13 incarichi e collaborazioni, 14 selezioni per studenti, 15 borse di studio e di ricerca
  categorie: { 12: 'Procedure selettive e di reclutamento', 13: 'Affidamento incarichi e collaborazioni', 14: 'Procedure selettive per studenti', 15: 'Borse di studio e di ricerca' },
  testo(s) {
    const ent = { quot: '"', apos: "'", amp: '&', nbsp: ' ', lt: '<', gt: '>', rsquo: "'", lsquo: "'", ldquo: '"', rdquo: '"', ndash: '-', mdash: '-', hellip: '...' };
    return String(s || '').replace(/<[^>]*>/g, ' ').replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d))
      .replace(/&([a-zA-Z]+);/g, (m, n) => ent[n] ?? m).replace(/\s+/g, ' ').trim();
  },
  data(s) {
    const m = String(s).match(/\b(0?[1-9]|[12]\d|3[01])[\/.-](0?[1-9]|1[0-2])[\/.-](20\d{2})\b/);
    return m ? `${m[3]}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}` : null;
  },
  async raccogli(get, oggi) {
    const urlFonte = 'https://alboufficiale.unipi.it/';
    const dopo = new Date(Date.parse(oggi) - 60 * 864e5).toISOString().slice(0, 10);
    const post = [];
    for (let pagina = 1; pagina <= 5; pagina++) {
      const url = `https://alboufficiale.unipi.it/wp-json/wp/v2/posts?categories=${Object.keys(this.categorie).join(',')}&after=${dopo}T00:00:00&per_page=100&page=${pagina}&_fields=id,date,link,title,content,categories,publishpress_future_action`;
      const p = await get(url);
      if (!Array.isArray(p)) throw new Error('Albo Unipi: risposta REST inattesa');
      post.push(...p);
      if (p.length < 100) break;
    }
    if (post.length === 0) throw new Error('Albo Unipi: nessun post negli ultimi 60 giorni, API cambiata?');
    // atti successivi al bando: commissioni, esiti, criteri, ammessi, rettifiche...
    const scarta = /^(esito|nomina|criteri|elenco|approvazione|rettifica|calendario|convocazione|diario|graduatori|verbal|annullament|p\.u\. annullament|revoca|proroga lavori|dr di nomina|decreto di (nomina|approvazione))|nomina commission|esito della selezione|procedura valutativa|proroga mandato|commissione paritetica/i;
    // ...e deve parlare di una selezione (fuori le procedure valutative interne art. 24 e gli avvisi di servizio)
    const bando = /\b(bando|avviso|selezion|procedura comparativa|incaric|borsa|borse|collaborazion|tutor|contratt|posto|posti|rtt|master|ammission)/i;
    const out = [];
    for (const x of post) {
      const titolo = this.testo(x.title?.rendered).replace(/^Pubblicazione Bando\s*[-–]\s*/i, '');
      if (!titolo || scarta.test(titolo) || !bando.test(titolo)) continue;
      const corpo = this.testo(x.content?.rendered);
      // scadenza: scritta nel testo del post se c'è; altrimenti la fine pubblicazione programmata (l'albo ritira il bando alla scadenza delle domande).
      // shortcut: i post senza né l'una né l'altra (molte borse di ricerca) hanno la scadenza solo nel PDF e vengono saltati.
      const nel = corpo.match(/scadenza[^0-9]{0,40}(\d{1,2}[\/.-]\d{1,2}[\/.-]20\d{2})/i);
      let scadenza = nel ? this.data(nel[1]) : null;
      const fut = x.publishpress_future_action;
      if (!scadenza && fut?.enabled && fut.date) {
        const d = new Date(fut.date.replace(' ', 'T') + 'Z');
        if (d.getUTCHours() < 3) d.setUTCDate(d.getUTCDate() - 1); // "termina alle 00:59 del 17/01" = domande entro il 16/01
        // shortcut: affissioni oltre 75 giorni sono pubblicità legale (procedure, avvisi annuali), non una scadenza: si saltano
        if (d - Date.parse(x.date) < 75 * 864e5) scadenza = d.toISOString().slice(0, 10);
      }
      if (!scadenza || scadenza < oggi) continue;
      const pdf = (x.content?.rendered || '').match(/href="(https?:[^"]+\.pdf)"/i);
      const dip = titolo.match(/(Dipartimento (?:di |dell'|dell’|della )[^(,:\-–]+?)(?=\s+(?:GSD|SSD|PROGETTI)\b|[(,:\-–]|$)/i);
      out.push({
        id: `albo-unipi-${x.id}`, fonte: 'Albo Unipi', ente: this.ente, titolo, scadenza,
        pubblicato: String(x.date || '').slice(0, 10) || undefined,
        url: x.link || (pdf && pdf[1]), urlFonte,
        dipartimento: dip ? dip[1].trim() : undefined,
        extra: [x.categories.map(c => this.categorie[c]).filter(Boolean).join(', '), corpo.slice(0, 300)].filter(Boolean).join(' · '),
      });
    }
    return out;
  },
});
