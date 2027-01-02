// Controle van het zoeken naar steden en dorpen op de echte kaart (de schets: plaatstest.js).
// node tools/tests/plaatskaart.js [url van de kaart] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/',OUT=process.argv[3];
(async()=>{
 const b=await chromium.launch();let fout=0;
 const run=async(naam,vp)=>{
  const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',naam+':',n,v?'':JSON.stringify(x));if(!v)fout++};
  const p=await (await b.newContext({viewport:vp,deviceScaleFactor:OUT?2:1})).newPage(),urls=[];
  p.on('pageerror',e=>ok('geen paginafout',false,e.message));p.on('request',r=>/places\.json/.test(r.url())&&urls.push(r.url()));
  const foto=x=>OUT?p.screenshot({path:`${OUT}/kaart-${naam}-${x}.png`}):0;
  await p.goto(U);await p.waitForFunction(()=>document.getElementById('q').dataset.klaar,null,{timeout:60000});
  ok('plaatsen pas laden bij het zoeken',!urls.length);
  await p.click('#q');await p.fill('#q','Innsbruck');await p.waitForFunction(()=>/stad ·/.test(zkr.innerText),null,{timeout:30000});
  const typ=async q=>{await p.fill('#q',q);return p.$$eval('#zkr li',L=>L.map(l=>[l.querySelector('b')?.innerText,l.querySelector('small')?.innerText]))};
  for(const [q,n,g] of [['Innsbruck','Innsbruck','stad'],['Chamonix','Chamonix-Mont-Blanc','stad'],['Vaduz','Vaduz','Liechtenstein'],['Franz-Senn','Franz-Senn-Hütte','hut'],['Rimpfishhorn','Rimpfischhorn','top']]){const r=await typ(q);ok('zoek '+q,r[0]?.[0]===n&&r[0][1].includes(g),r)}
  await typ('Innsbruck');await foto('lijst');
  const kies=async q=>{await p.fill('#q',q);await p.press('#q','Enter')},
   vrij=s=>p.evaluate(s=>{const e=document.querySelector(s).getBoundingClientRect(),m=document.querySelector('#map').getBoundingClientRect(),a=document.querySelector('#side'),q=a.classList.contains('open')&&a.getBoundingClientRect();
    return e.left>=m.left&&e.right<=m.right&&e.top>=m.top&&e.bottom<=m.bottom&&(!q||e.right<=q.left||e.bottom<=q.top)},s);
  await kies('Neustift im Stubaital');await p.waitForSelector('.maplibregl-popup .pgo');ok('plaats met naam in beeld',/Neustift im Stubaital\s+Dorp · Tirol/.test(await p.innerText('.maplibregl-popup'))&&await vrij('.maplibregl-popup'));
  await p.waitForTimeout(1500);await foto('plaats');
  await p.click('.pgo');await p.waitForFunction(()=>/^#tocht=@/.test(location.hash),null,{timeout:45000});ok('route vanaf het dorp',true);
  const h=await p.evaluate(()=>location.hash);await kies('Fulpmes');await p.waitForSelector('.speld');await p.waitForTimeout(500);ok('tijdens een tocht: speld in beeld, tocht blijft gelijk',await vrij('.speld')&&h===await p.evaluate(()=>location.hash));await foto('tocht');
  await p.click('#close');ok('speld weg na sluiten',!await p.locator('.speld').count());
  await kies('Franz-Senn-Hütte');await p.waitForSelector('#hut:not([hidden])');ok('hut gaat open',/Franz-Senn/.test(await p.innerText('#hut')));
  await kies('Zermatt');await p.waitForSelector('.maplibregl-popup .pgo');ok('hutpaneel dicht bij een plaats',!await p.evaluate(()=>document.querySelector('#side').classList.contains('open')));
  ok('één keer geladen',urls.length===1,urls)};
 await Promise.all([['computer',{width:1280,height:900}],['telefoon',{width:375,height:800}]].map(a=>run(...a).catch(e=>{fout++;console.log('FOUT test liep vast',a[0],e.message)})));
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
