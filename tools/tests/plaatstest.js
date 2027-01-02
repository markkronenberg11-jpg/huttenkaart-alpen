// Controle van het zoeken naar steden en dorpen in de schets.
// node tools/tests/plaatstest.js [url van de schets] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3];
(async()=>{
 const b=await chromium.launch();let fout=0;
 const run=async(naam,vp)=>{
  const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',naam+':',n,v?'':JSON.stringify(x));if(!v)fout++};
  const p=await (await b.newContext({viewport:vp,deviceScaleFactor:OUT?2:1})).newPage(),urls=[];
  p.on('pageerror',e=>ok('geen paginafout',false,e.message));p.on('request',r=>/places\.json/.test(r.url())&&urls.push(r.url()));
  const foto=x=>OUT?p.screenshot({path:`${OUT}/plaats-${naam}-${x}.png`}):0;
  await p.goto(U+'#kaart');await p.waitForSelector('#m2 canvas',{timeout:45000});
  ok('plaatsen pas laden bij het zoeken',!urls.length);
  await p.click('#zk');await p.fill('#zk','Großglockner');await p.waitForFunction(()=>/top ·/.test(zkr.innerText),null,{timeout:45000});await p.fill('#zk','Innsbruck');await p.waitForFunction(()=>/stad ·/.test(zkr.innerText),null,{timeout:45000});
  const typ=async q=>{await p.fill('#zk',q);return p.$$eval('#zkr li',L=>L.map(l=>[l.querySelector('b')?.innerText,l.querySelector('small')?.innerText]))};
  for(const [q,n,g] of [['Innsbruck','Innsbruck','stad · Tirol'],['neustift im','Neustift im Stubaital','dorp · Tirol'],['Chamonix','Chamonix-Mont-Blanc','stad'],['Brixen','Brixen - Bressanone','stad'],['Sankt Anton am','St. Anton am Arlberg','Tirol'],['Zermat','Zermatt','Wallis'],['Insbruck','Innsbruck','stad'],['Milaan','Milano','stad'],['München','München','Beieren'],['Bled','Bled','Slovenië'],['Obergurgl','Obergurgl','dorp'],['Igls','Igls','stadsdeel']]){
   const r=await typ(q);ok('zoek '+q,r[0]?.[0]===n&&r[0][1].includes(g),r)}
  for(const [q,n] of [['Franz-Senn','Franz-Senn-Hütte'],['Rimpfishhorn','Rimpfischhorn'],['Mont Blanc','Mont Blanc']]){const r=await typ(q);ok('hut of top blijft vindbaar: '+q,r.some(x=>x[0].startsWith(n)),r)}
  const r=await typ('Innsbruck');ok('ook hutten bij Innsbruck',r.some(x=>/^hut/.test(x[1])),r);await foto('lijst');
  const ms=await p.evaluate(()=>{const t=performance.now();for(const q of ['s','sa','ins','insbruk','rimpfishhorn']){zk.value=q;zk.dispatchEvent(new Event('input'))}return (performance.now()-t)/5});console.log('   gemiddeld',Math.round(ms),'ms per toets');ok('snel genoeg',ms<250,ms);
  await typ('Neustift im Stubaital');await p.press('#zk','Enter');await p.waitForSelector('.speld');await p.waitForTimeout(1500);
  const C=await p.evaluate(()=>{const e=document.querySelector('.speld').getBoundingClientRect(),x=e.left+e.width/2,y=e.bottom-3,t=document.elementFromPoint(x,y);return [!!t?.closest('#m2'),x,y]});
  ok('speld in beeld, niet onder een paneel',C[0],C);ok('paneel met de naam',/Neustift im Stubaital/.test(await p.innerText('#pl h3')));await foto('gekozen');
  await p.click('#pvan');await p.waitForSelector('#tnm',{timeout:45000});
  ok('tocht begint in het dorp',/Neustift im Stubaital/.test(await p.innerText('#pl')));ok('speld weg',!await p.locator('.speld').count());
  await p.fill('#zk','Fulpmes');await p.press('#zk','Enter');await p.waitForSelector('.speld');ok('tijdens een tocht: alleen erheen',await p.locator('#tnm').count()===1&&!await p.locator('#pvan').count());
  ok('één keer geladen',urls.length===1,urls)};
 await Promise.all([['computer',{width:1280,height:900}],['telefoon',{width:375,height:800}]].map(a=>run(...a).catch(e=>{fout++;console.log('FOUT test liep vast',a[0],e.message)})));
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
