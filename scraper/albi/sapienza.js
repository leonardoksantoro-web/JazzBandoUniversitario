// Albo Sapienza: https://web.uniroma1.it/trasparenza/bandi_concorso (Amministrazione trasparente) — docenze, master, incarichi, borse, ricerca di tutte le strutture
registraAlbo({
  slug: 'sapienza',
  ente: 'Sapienza Università di Roma',
  // percorso della vista → tipo (null = decide il classificatore a parole chiave)
  categorie: {
    'bandi_concorso_docenti/66': 'Docenza a contratto', // conferimento incarichi di insegnamento
    'bandi_concorso_docenti/79': 'Docenza a contratto', // professori a contratto
    'bandi_concorso_docenti/74': 'Docenza a contratto', // incarichi di insegnamento nei master
    'bandi_concorso_incarichi/67%2B68%2B72%2B65': null, // incarichi di collaborazione esterna (anche tutorato)
    'bandi_concorso_borse/1136%2B1137%2B1138%2B1139%2B1140%2B1141%2B1142%2B1143%2B1144%2B1145%2B1146%2B1147%2B69%2B71%2B73': null, // borse di studio, ricerca, collaborazione
    'bandi_concorso_ar/70': 'Assegno di ricerca',
    'bandi_concorso_docenti/2791': 'Contratto di ricerca',
    'bandi_concorso_docenti/2789': 'Contratto di ricerca',
    'bandi_concorso_docenti/2798': 'Incarico di ricerca',
    'bandi_concorso_docenti/2797': 'Post-doc',
  },
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCharCode(parseInt(n, 16)))
      .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const base = 'https://web.uniroma1.it/trasparenza/';
    // le viste sono ordinate per data di pubblicazione decrescente: si sfoglia finché l'ultima voce è più vecchia di 60 giorni
    const soglia = new Date(Date.parse(oggi) - 60 * 864e5).toISOString().slice(0, 10);
    const out = [];
    let totale = 0;
    for (const [cat, tipo] of Object.entries(this.categorie)) {
      const urlFonte = base + cat;
      for (let pagina = 0; pagina < 5; pagina++) {
        await new Promise(r => setTimeout(r, 700)); // cortesia verso il server
        // senza parametri la vista mostra solo il modulo di ricerca: keys vuoto la fa partire
        const html = await get(`${urlFonte}?keys=&field_bis_nome_struttura_tid=All&items_per_page=50&page=${pagina}`);
        const voci = html.split(/<div class="views-row views-row-\d+/).slice(1).filter(v => v.includes('dettaglio_bando_albo/'));
        let ultimaPub = '';
        for (const v of voci) {
          const a = v.match(/href="\/trasparenza\/dettaglio_bando_albo\/(\d+)">([\s\S]*?)<\/a>/);
          const pub = v.match(/Data pubblicazione bando:[\s\S]*?content="(\d{4}-\d{2}-\d{2})/);
          const sc = v.match(/Data scadenza bando:[\s\S]*?content="(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})/);
          const strutt = v.match(/views-field-field-(?:bis-nome-struttura|user-centro-spesa-ugov)">\s*<em[^>]*>([\s\S]*?)<\/em>/);
          const ssd = v.match(/GSD e SSD: <\/strong>\s*<div class="field-content">([\s\S]*?)<\/div>/);
          if (!a) continue;
          totale++;
          if (pub && pub[1] <= oggi) ultimaPub = pub[1]; // ignora date di pubblicazione sbagliate nel futuro (es. 2108)
          if (!sc || sc[1] < oggi) continue;
          const titolo = this.testo(a[2]);
          if (/\b(graduatori|esit[oi]|approvazione atti|rettific|annullament)/i.test(titolo)) continue;
          const r = {
            id: 'albo-sapienza-' + a[1], fonte: 'Albo Sapienza', ente: this.ente, titolo,
            scadenza: sc[1], url: base + 'dettaglio_bando_albo/' + a[1], urlFonte,
            extra: (cat.startsWith('bandi_concorso_incarichi') ? 'incarico di collaborazione esterna ' : '') + (ssd ? 'SSD ' + this.testo(ssd[1]) : ''),
          };
          if (sc[2] !== '00:00') r.ora = sc[2];
          if (pub && pub[1] <= oggi) r.pubblicato = pub[1];
          if (strutt) r.dipartimento = this.testo(strutt[1]);
          // le viste di docenza contengono anche tutorato e servizi agli studenti: lì il tipo è solo un suggerimento
          if (tipo) r[tipo === 'Docenza a contratto' ? 'tipo' : 'tipoCerto'] = tipo;
          out.push(r);
        }
        if (voci.length < 50 || !ultimaPub || ultimaPub < soglia) break;
      }
    }
    if (!totale) throw new Error('Sapienza: nessun bando letto, struttura cambiata?');
    // lo stesso bando può stare in due viste: tengo la prima
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
