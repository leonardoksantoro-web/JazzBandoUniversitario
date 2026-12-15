// Albo UniGe: incarichi.unige.it (piattaforma Contratti/Incarichi online, una pagina per Scuola/ufficio) — affidamenti di insegnamento, didattica integrativa, supporto alla didattica e tutor
registraAlbo({
  slug: 'unige',
  ente: 'Università di Genova',
  testo(s) {
    const ent = { quot: '"', apos: "'", amp: '&', nbsp: ' ', lt: '<', gt: '>', rsquo: "'", ndash: '-', agrave: 'à', egrave: 'è', eacute: 'é', igrave: 'ì', ograve: 'ò', ugrave: 'ù' };
    return String(s || '').replace(/<[^>]*>/g, ' ').replace(/&#0*(\d+);/g, (_, d) => String.fromCodePoint(+d))
      .replace(/&([a-zA-Z]+);/g, (m, n) => ent[n] ?? m).replace(/\s+/g, ' ').trim();
  },
  async raccogli(get, oggi) {
    const BASE = 'https://incarichi.unige.it';
    const home = String(await get(BASE + '/home'));
    // gli uffici (Scuole, CIELI, uffici centrali) sono link /home?ufficio=<nome>
    const uffici = [...new Set([...home.matchAll(/href="\/home\?ufficio=([^"]+)"/g)].map(m => this.testo(m[1])))];
    if (uffici.length === 0) throw new Error('Albo UniGe: nessun ufficio in incarichi.unige.it/home, struttura cambiata?');
    const out = [];
    let procedure = 0;
    for (const ufficio of uffici) {
      const urlFonte = `${BASE}/home?ufficio=${encodeURIComponent(ufficio)}`;
      const blocchi = String(await get(urlFonte)).split('<div class="procedura">').slice(1);
      procedure += blocchi.length;
      for (const b of blocchi) {
        const sc = b.match(/Scadenza:\s*(\d{2})\/(\d{2})\/(\d{4})\s+(\d{2}:\d{2})/);
        const a = b.match(/<strong>\s*<a href="(\/home\/procedure\/(\d+))[^"]*">([\s\S]*?)<\/a>/);
        if (!sc || !a) continue;
        const scadenza = `${sc[3]}-${sc[2]}-${sc[1]}`;
        const stato = this.testo((b.match(/class="label[^"]*">([^<]*)/) || [])[1]);
        if (scadenza < oggi || (stato && !/APERTA/i.test(stato))) continue;
        const titolo = this.testo(a[3]);
        out.push({
          id: `albo-unige-${a[2]}`, fonte: 'Albo UniGe', ente: this.ente, titolo, scadenza, ora: sc[4],
          url: BASE + a[1], urlFonte,
          extra: [ufficio, this.testo((b.match(/<div class="text-no-wrap">([\s\S]*?)<\/div>/) || [])[1]).slice(0, 400)].join(' · '),
        });
      }
    }
    if (procedure === 0) throw new Error('Albo UniGe: nessuna procedura in nessun ufficio, struttura cambiata?');
    return out;
  },
});
