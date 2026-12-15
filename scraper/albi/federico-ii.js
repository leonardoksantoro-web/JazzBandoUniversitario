// Albo Federico II: https://www.unina.it/it/ateneo/concorsi-e-borse-di-studio/<sezione> — docenze, didattica integrativa, borse, collaborazioni, consulenze, incarichi di ricerca di tutti i dipartimenti
registraAlbo({
  // link relativo → assoluto (nel nodo Code di n8n la classe URL non esiste)
  assoluto(h, base) { if (/^https?:\/\//i.test(h)) return h; const o = base.match(/^https?:\/\/[^/]+/)[0]; return h.startsWith('/') ? o + h : base.replace(/[^/]*$/, '') + h; },
  slug: 'federico-ii',
  ente: 'Università di Napoli Federico II',
  // sezione → [tipo, certo?]: se non certo è solo un suggerimento e decidono le parole del titolo
  sezioni: {
    'contratti-di-docenza': ['Docenza a contratto', false], // contiene anche didattica integrativa
    'affidamenti': ['Docenza a contratto', false],
    'borse-di-ricerca': ['Borsa di ricerca', true],
    'collaborazioni-esterne': ['Collaborazione', false],
    'consulenze-professionali': ['Collaborazione', false],
    'prestazioni-occasionali': ['Collaborazione', false],
    'incarichi-di-ricerca': ['Incarico di ricerca', false], // tabella scritta a mano, non a schede
  },
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCharCode(parseInt(n, 16)))
      .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/[​\s]+/g, ' ').trim();
  },
  // "17/12/26" o "17/12/2026" → "2026-12-17"
  iso(g, m, a) { return `${a.length === 2 ? '20' + a : a}-${m.padStart(2, '0')}-${g.padStart(2, '0')}`; },
  async raccogli(get, oggi) {
    const out = [];
    let totale = 0;
    for (const [sez, [tipo, certo]] of Object.entries(this.sezioni)) {
      const urlFonte = 'https://www.unina.it/it/ateneo/concorsi-e-borse-di-studio/' + sez;
      if (out.length || totale) await new Promise(r => setTimeout(r, 1000)); // cortesia verso il server
      // i bandi scaduti restano nella pagina dentro commenti HTML: vanno tolti prima di leggere
      const html = String(await get(urlFonte)).replace(/<!--[\s\S]*?-->/g, '');
      const voci = [];
      if (sez === 'incarichi-di-ricerca') {
        // fisarmonica per struttura → riquadro con il codice → "n. 1 incarico ..." → link al bando | Termine presentazione domande gg/mm/aaaa ore hh.mm
        for (const strutt of html.split('accordion-button').slice(1)) {
          const dip = this.testo((strutt.match(/^[^>]*>([\s\S]*?)<\/button>/) || [])[1] || '');
          for (const b of strutt.split('portlet-msg-info').slice(1)) {
            const sc = b.match(/<a href="([^"]+)"[^>]*>[^<]*<\/a>\s*\(pubbl\. il (\d{1,2})\/(\d{1,2})\/(\d{4})\)[\s\S]{0,80}?Termine presentazione domand[ea]\s*<\/strong>(?:\s|&nbsp;)*(\d{1,2})\/(\d{1,2})\/(\d{4})(?:[\s\S]{0,60}?ore\s*<\/strong>\s*(\d{1,2})[.:](\d{2}))?/);
            const cod = this.testo((b.match(/<strong>([\s\S]*?)<\/strong>/) || [])[1] || '');
            const ogg = this.testo((b.match(/<li>([\s\S]*?)<ul>/) || [])[1] || '');
            if (!sc || !ogg) continue;
            voci.push({ cod, dip, titolo: `Incarico di ricerca ${cod}: ${ogg}`, url: this.assoluto(sc[1], urlFonte),
              pubblicato: this.iso(sc[2], sc[3], sc[4]), scadenza: this.iso(sc[5], sc[6], sc[7]), ora: sc[8] ? sc[8].padStart(2, '0') + ':' + sc[9] : undefined });
          }
        }
      } else {
        for (const c of html.split('card-bandi card').slice(1)) {
          const sc = c.match(/Termine presentazione domanda:\s*(\d{1,2})\/(\d{1,2})\/(\d{2,4})(?:\s+(\d{1,2}):(\d{2}))?/);
          const pub = c.match(/Pubblicazione:\s*(\d{1,2})\/(\d{1,2})\/(\d{2,4})/);
          const a = c.match(/<a href="(https:\/\/www\.unina\.it\/[^"?]+)/);
          if (!sc || !a) continue;
          voci.push({
            cod: this.testo((c.match(/Codice identificativo:([\s\S]*?)<\/div>/) || [])[1] || ''),
            dip: this.testo((c.match(/<h4 class="card-title">([\s\S]*?)<\/h4>/) || [])[1] || ''),
            titolo: this.testo((c.match(/<p>([\s\S]*?)<\/p>/) || [])[1] || '').replace(/[\s(,–-]+$/, ''), // l'elenco tronca i titoli lunghi
            url: a[1], pubblicato: pub ? this.iso(pub[1], pub[2], pub[3]) : undefined,
            scadenza: this.iso(sc[1], sc[2], sc[3]), ora: sc[4] ? sc[4].padStart(2, '0') + ':' + sc[5] : undefined,
          });
        }
      }
      totale += voci.length;
      for (const v of voci) {
        if (v.scadenza < oggi || !v.titolo || /^(esito|graduatoria|rettifica|approvazione atti)/i.test(v.titolo)) continue;
        const r = {
          id: 'albo-federico-ii-' + v.url.replace(/^https:\/\/www\.unina\.it\//, '').replace(/[^a-z0-9_-]+/gi, '-').slice(-100),
          fonte: 'Albo Federico II', ente: this.ente, titolo: v.titolo, scadenza: v.scadenza, ora: v.ora, pubblicato: v.pubblicato,
          url: v.url, urlFonte, dipartimento: v.dip || undefined, extra: v.cod,
        };
        if (tipo) r[certo ? 'tipoCerto' : 'tipo'] = tipo;
        // "attività didattiche integrative" sfugge al classificatore a parole chiave
        if (/didattic\w* integrativ/i.test(v.titolo)) r.tipoCerto = 'Didattica integrativa';
        out.push(r);
      }
    }
    if (!totale) throw new Error('Federico II: nessun bando letto, struttura cambiata?');
    const visti = new Set();
    return out.filter(r => !visti.has(r.id) && visti.add(r.id));
  },
});
