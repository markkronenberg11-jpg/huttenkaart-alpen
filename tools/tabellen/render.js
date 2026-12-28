// Leest huttenwebsites met een echte browser, voor pagina's die met JavaScript laden, en noteert reserveerlinks.
//   node tools/tabellen/render.js lijst.csv      (kolommen Id<TAB>Hut<TAB>Website, uitvoer /tmp/w/ren/<id>.json)
// Reserveringssites zelf worden niet geladen (zie CLAUDE.md), alleen hun adres wordt bewaard. Houdt zich aan robots.txt.
const { chromium } = require('playwright'), fs = require('fs');
const UA = 'hut-map-builder/0.1 (personal project)', D = '/tmp/w/ren/';
const BOEK = /hut-reservation\.org|alpsonline\.org|huetten-?holiday|easy-?booking|feratel|deskline|bookingsystem|booking-system|seekda|casablanca|resmio|simplybook|book(ing)?\.|\/book|buchung|reservier|widget\.|bookingaustria|hotels\.app|smoobu|lodgify|beds24|capcorn|kognitiv/i;
const DICHT = /hut-reservation\.org|alpsonline\.org|google-analytics|googletagmanager|facebook|doubleclick|youtube|\.(mp4|woff2?)(\?|$)/i;
const WEL = /preis|tarif|reserv|buch|zimmer|n[äa]e?chtig|[üu]e?bernacht|schlaf|unterkunft|lager|h[üu]e?tte(?!nlexikon)/i;
const NIET = /datenschutz|impressum|agb|kletterhalle|\.(jpe?g|png|gif|zip|gpx|mp4)$|mailto:|tel:|\/(en|it|fr|nl)\//i;
(async () => {
  fs.mkdirSync(D, { recursive: true });
  const L = fs.readFileSync(process.argv[2], 'utf8').trim().split('\n').map(l => l.split('\t')).filter(r => !fs.existsSync(D + r[0] + '.json'));
  const br = await chromium.launch();
  const robots = {};
  const mag = async (ctx, u) => {
    const o = new URL(u); let r = robots[o.host];
    if (!r) {
      let t = ''; try { const x = await ctx.request.get(o.origin + '/robots.txt', { timeout: 8000 }); if (x.ok()) t = await x.text(); } catch (e) {}
      r = []; let ons = false, vorig = '';
      for (const l of t.split('\n')) { const m = l.match(/^\s*(user-agent|disallow)\s*:\s*(\S*)/i); if (!m) continue; const k = m[1].toLowerCase();
        if (k == 'user-agent') { ons = (vorig == k && ons) || m[2] == '*'; } else if (ons && m[2]) r.push(m[2]); vorig = k; }
      robots[o.host] = r;
    }
    return !r.some(p => new RegExp('^' + p.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\\\$$/, '$')).test(o.pathname + o.search));
  };
  const een = async r => {
    const ctx = await br.newContext({ userAgent: UA, locale: 'de-AT' }), pag = {}, res = {}, fout = [];
    await ctx.route(x => DICHT.test(x.href), x => x.abort());
    const p = await ctx.newPage(); p.setDefaultTimeout(8000);
    p.on('request', q => { const u = q.url(); if (/hut-reservation\.org|alpsonline\.org|huetten-?holiday\.com\/huts|easy-?booking|feratel|deskline/i.test(u)) res[u.slice(0, 250)] = 'geladen'; });
    p.on('dialog', d => d.dismiss());
    const rij = r[2].split(' ').map(u => [0, u]), gez = new Set();
    while (rij.length && Object.keys(pag).length < 6) {
      rij.sort((a, b) => a[0] - b[0]); const [n, u] = rij.shift(); if (gez.has(u)) continue; gez.add(u);
      try {
        if (!await mag(ctx, u)) { fout.push([u, 'robots.txt']); continue; }
        const a = await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 15000 });
        if (!a || a.status() >= 400) { fout.push([u, a && a.status()]); continue; }
        await p.waitForTimeout(1800);
        const x = await p.evaluate(() => { document.querySelectorAll('tr').forEach(t => t.querySelectorAll('td,th').forEach(c => c.append(' | ')));
          return { t: document.body.innerText, l: [...document.querySelectorAll('a[href]')].map(a => [a.href.split('#')[0], a.innerText.trim().slice(0, 80)]), f: [...document.querySelectorAll('iframe')].map(f => f.src || f.dataset.src || '') }; });
        pag[p.url()] = x.t.replace(/\n{2,}/g, '\n').slice(0, 40000);
        for (const f of x.f) if (BOEK.test(f)) res[f.slice(0, 250)] = 'iframe op ' + p.url();
        const h = new URL(p.url()).host.replace(/^www\./, '');
        for (const [l, a] of x.l) {
          if (!/^http/.test(l) || NIET.test(l)) continue;
          if (BOEK.test(l) || /buch|reserv/i.test(a)) res[l.slice(0, 250)] = res[l] || a;
          if (new URL(l).host.replace(/^www\./, '') != h || /\.pdf$/i.test(l)) continue;
          if (WEL.test(a + new URL(l).pathname) && (n == 0 || /preis|tarif/i.test(a + l))) rij.push([/preis|tarif/i.test(a + l) ? 1 : /[üu]e?bernacht|zimmer|n[äa]e?cht|reserv|buch/i.test(a + l) ? 2 : 3, l]);
        }
      } catch (e) { fout.push([u, String(e).slice(0, 90)]); }
    }
    await ctx.close();
    fs.writeFileSync(D + r[0] + '.json', JSON.stringify({ hut: r[1], pag, fout, reserveren: res }));
  };
  const w = async () => { while (L.length) { const r = L.shift(); try { await Promise.race([een(r), new Promise((_, j) => setTimeout(() => j('tijd'), 90000))]); } catch (e) { console.log(r[1], String(e).slice(0, 100)); } } };
  await Promise.all([...Array(8)].map(w)); await br.close(); console.log('KLAAR'); process.exit();
})();
