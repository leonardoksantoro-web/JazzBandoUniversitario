// Albo Palermo: https://www.unipa.it/albo.html (Albo ufficiale di Ateneo, Titulus) — bandi di dipartimenti e uffici: docenze, didattica integrativa, tutor, borse, incarichi
registraAlbo({
  slug: 'palermo',
  ente: 'Università di Palermo',
  testo(s) {
    return s.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCharCode(parseInt(n, 16)))
      .replace(/&agrave;/g, 'à').replace(/&egrave;/g, 'è').replace(/&eacute;/g, 'é').replace(/&igrave;/g, 'ì').replace(/&ograve;/g, 'ò').replace(/&ugrave;/g, 'ù')
      .replace(/&[lr]squo;/g, "'").replace(/&[lr]dquo;/g, '"').replace(/&ndash;/g, '–').replace(/&deg;/g, '°').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, ' ')
      .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/[​\s]+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const urlFonte = 'https://www.unipa.it/albo.html';
    // la pagina contiene in un colpo solo tutto l'albo in pubblicazione
    const html = await get(urlFonte);
    const voci = String(html).split('<div class="panel panel-default page-row">').slice(1);
    if (!voci.length) throw new Error('Palermo: nessuna pubblicazione letta, struttura cambiata?');
    const iso = d => d.split('/').reverse().join('-');
    // tengo solo i bandi: fuori atti di procedura (colloqui, criteri, verbali, commissioni, esiti) e gare/acquisti
    const bando = /\b(bando|bandi|selezion|procedura comparativa|procedura selettiva|conferimento|attribuzione|affidamento di n|copertura)/i;
    const scarta = /avviso (?:\w+ )?colloqui|svolgimento dei colloqui|criteri|verbale|nomina|commission|sorteggio|graduatori|esit[oi]\b|convocazion|rettific|annullament|revoca|sostituzione|approvazione|aggiudicazion|affidamento diretto|a contrarre|fornitur|procedura aperta|concessione|\belezion|regolamento|proroga|prova didattica|estrazione|ammess[ie]|scorrimento|errata corrige|progressione|responsabile del progetto|d\.\s?lgs\.?\s?36\/2023/i;
    const out = [];
    for (const v of voci) {
      const num = v.match(/Pubblicazione n\.(\d+) del (\d{2}\/\d{2}\/\d{4})/);
      const durata = v.match(/Durata pubblicazione:\s*<\/strong>\s*dal\s*(\d{2}\/\d{2}\/\d{4})\s*al\s*(\d{2}\/\d{2}\/\d{4})/);
      const doc = v.match(/Documento:\s*<\/strong>\s*<a href="([^"]+)"/);
      const titolo = this.testo((v.match(/class="panel-body">([\s\S]*?)(?:<ul|<\/div>)/) || [])[1] || '');
      if (!num || !durata || !doc || !titolo) continue;
      // shortcut: l'albo non riporta la scadenza della domanda; si usa la fine della pubblicazione,
      // che per i bandi coincide di regola col termine (servirebbe leggere il PDF per esserne certi)
      // se il titolo dice "scade il gg/mm/aaaa" vale quello
      const scade = titolo.match(/scad\w* (?:il )?(\d{2}\/\d{2}\/\d{4})/i);
      const scadenza = iso(scade ? scade[1] : durata[2]);
      if (scadenza < oggi || !bando.test(titolo) || scarta.test(titolo)) continue;
      const da = this.testo((v.match(/Pubblicato da:\s*<\/strong>([\s\S]*?)<\/li>/) || [])[1] || '');
      const dip = da.match(/\b(Dipartimento [^-–]+?|Scuola [^-–]+?)\s*(?:[-–(]|$)/i);
      const r = {
        id: `albo-palermo-${num[2].slice(-4)}-${num[1]}`, fonte: 'Albo Palermo', ente: this.ente,
        titolo, scadenza, pubblicato: iso(durata[1]), url: doc[1], urlFonte,
      };
      if (dip) r.dipartimento = dip[1].trim();
      // il classificatore legge "affidamento" come docenza: qui i casi senza ambiguità
      if (/incarich?[oi] di ricerca/i.test(titolo)) r.tipoCerto = 'Incarico di ricerca';
      else if (/didattic\w* integrativ/i.test(titolo) && !/tutor/i.test(titolo)) r.tipoCerto = 'Didattica integrativa';
      else if (/lavoro autonomo|prestazione d.opera|opera intellettuale/i.test(titolo) && !/insegnament|docenz|tutor/i.test(titolo)) r.tipoCerto = 'Collaborazione';
      out.push(r);
    }
    return out;
  },
});
