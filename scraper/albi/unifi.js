// Albo Unifi: titulus.unifi.it/albo/ (albo ufficiale Titulus, una pagina con tutto il pubblicato) — bandi di dipartimento: borse di ricerca, incarichi di insegnamento, collaborazioni, tutor
registraAlbo({
  // link relativo → assoluto (nel nodo Code di n8n la classe URL non esiste)
  assoluto(h, base) { if (/^https?:\/\//i.test(h)) return h; const o = base.match(/^https?:\/\/[^/]+/)[0]; return h.startsWith('/') ? o + h : base.replace(/[^/]*$/, '') + h; },
  slug: 'unifi',
  ente: 'Università di Firenze',
  testo(s) {
    const ent = { agrave: 'à', egrave: 'è', eacute: 'é', igrave: 'ì', ograve: 'ò', ugrave: 'ù', Agrave: 'À', Egrave: 'È', rsquo: "'", lsquo: "'", ldquo: '"', rdquo: '"', ndash: '-', mdash: '-', quot: '"', apos: "'", nbsp: ' ', laquo: '"', raquo: '"', deg: '°', amp: '&', lt: '<', gt: '>' };
    return String(s || '').replace(/<[^>]*>/g, ' ').replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d))
      .replace(/&([a-zA-Z]+);/g, (m, n) => ent[n] ?? m).replace(/\s+/g, ' ').trim();
  },
  data(s) {
    const m = String(s).match(/\b(0?[1-9]|[12]\d|3[01])[\/.](0?[1-9]|1[0-2])[\/.](20\d{2})\b/);
    return m ? `${m[3]}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}` : null;
  },
  // alcuni dipartimenti aprono l'oggetto con la categoria del bando: solo allora il tipo è certo
  categoria(t) {
    const c = [[/^incarichi di insegnamento\b/i, 'Docenza a contratto'], [/^incarichi di tutorato\b/i, 'Tutorato'], [/^borse? di ricerca\b/i, 'Borsa di ricerca'], [/^(incarichi|incarico) di lavoro autonomo\b|^lavoro autonomo\b/i, 'Collaborazione']];
    return (c.find(([re]) => re.test(t)) || [])[1];
  },
  async raccogli(get, oggi) {
    const urlFonte = 'https://titulus.unifi.it/albo/';
    const html = String(await get(urlFonte));
    const righe = html.split('<tr>').slice(2);
    if (righe.length < 20) throw new Error('Albo Unifi: ' + righe.length + ' righe, struttura cambiata?');
    // è un bando (avviso/selezione/procedura comparativa) per una posizione...
    const bando = /\b(bando|avviso|procedura (di valutazione )?comparativa|selezione|manifestazione di interesse)\b/i;
    const posizione = /\b(borsa|borse|assegn|incaric|insegnament|docenz|tutor|collaborazion|lavoro autonomo|contratt|post-?doc|ricercat|didattica integrativa|esercitazion|cultore|seminari)/i;
    // ...e non un atto successivo o un acquisto
    const scarta = /nomina (della |di )?commission|commissione giudicatrice|approvazione (degli )?atti|decreto di vincita|vincitor|graduatori|esito|rettifica|deserto|conclusione|risoluzione|integrativo|scorrimento|annullament|revoca|affidamento diretto|decisione a contrarre|determina a contrarre|proroga|elezion|convocazione|calendario|ammessi|premi(o)? di (laurea|studio|iscrizione)|\bgara\b|fornitura/i;
    const out = [];
    for (const r of righe) {
      const td = [...r.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => m[1]);
      if (td.length < 6) continue;
      const a = td[3].match(/<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/);
      if (!a) continue;
      const titolo = this.testo(a[2]);
      if (!bando.test(titolo) || !posizione.test(titolo) || scarta.test(titolo)) continue;
      // scadenza: quella scritta nell'oggetto se c'è, altrimenti la fine pubblicazione (all'albo il bando resta affisso fino alla scadenza)
      const nell = titolo.match(/scadenz[ae][^0-9]{0,40}(\d{1,2}[\/.]\d{1,2}[\/.]20\d{2})/i);
      const scadenza = this.data(nell ? nell[1] : this.testo(td[5]));
      if (!scadenza || scadenza < oggi) continue;
      const numero = this.testo(td[0]);
      const richiedente = this.testo(td[2]);
      const ora = titolo.match(/ore (\d{1,2})[:.](\d{2})/);
      out.push({
        id: `albo-unifi-${numero}-${this.data(this.testo(td[1]))?.slice(0, 4) || ''}`,
        fonte: 'Albo Unifi', ente: this.ente, titolo, scadenza,
        ora: ora ? `${ora[1].padStart(2, '0')}:${ora[2]}` : undefined,
        pubblicato: this.data(this.testo(td[4])) || undefined,
        url: this.assoluto(a[1].replace(/&amp;/g, '&'), urlFonte), urlFonte,
        dipartimento: /^Dipartimento/i.test(richiedente) ? richiedente.replace(/\s+-\s+.*$/, '') : undefined,
        extra: richiedente,
        tipoCerto: this.categoria(titolo),
      });
    }
    return out;
  },
});
