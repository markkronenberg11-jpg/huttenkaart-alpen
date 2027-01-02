// Controle van het weerbericht in de schets, met nagebootste antwoorden van Open-Meteo.
// node tools/tests/weerschets.js [url van de schets] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3];
const dagen=[...Array(7)].map((_,k)=>`2027-01-0${k+2}`);
const goed={daily:{time:dagen,weather_code:[86,85,71,2,73,95,61],temperature_2m_max:[-4.7,-10.3,-12.4,-9.4,-0.9,2.8,6],temperature_2m_min:[-10,-12,-14,-13,-9,-2,1],precipitation_sum:[4.6,4.3,1.4,0,10.5,8.9,15],snowfall_sum:[3.1,3,.9,0,7.3,0,0],precipitation_probability_max:[98,90,15,15,30,51,63],wind_gusts_10m_max:[80,38,70,73,58,68,65]},hourly:{freezing_level_height:Array(168).fill(2900)}};
const zoek=async(p,n)=>{for(let i=0;i<30;i++){await p.fill('#zk','');await p.fill('#zk',n);if(/Franz-Senn/.test(await p.innerText('#zkr')))break;await p.waitForTimeout(1000)}await p.press('#zk','Enter')};
(async()=>{
 const b=await chromium.launch();let fout=0;const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',n,v?'':x);if(!v)fout++};
 const run=async(naam,vp,schema)=>{
  const p=await (await b.newContext({viewport:vp,colorScheme:schema,deviceScaleFactor:OUT?2:1})).newPage(),urls=[];let stuk=false;
  p.on('pageerror',e=>ok(naam+': geen paginafout',false,e.message));
  await p.route('https://api.open-meteo.com/**',r=>{urls.push(r.request().url());return stuk?r.fulfill({status:429,json:{}}):r.fulfill({json:goed,headers:{'access-control-allow-origin':'*'}})});
  await p.route('**/prices.json',async r=>{await new Promise(k=>setTimeout(k,1500));await r.continue()}); // traag, zodat het venster opnieuw getekend wordt nadat je een dag koos
  const past=s=>p.evaluate(s=>{const e=document.querySelector(s);return e.scrollWidth<=e.clientWidth+1&&[...e.querySelectorAll('.wd button')].every(x=>x.scrollWidth<=x.clientWidth)},s);
  const foto=x=>OUT?p.screenshot({path:`${OUT}/schets-${naam}-${x}.png`}):0;
  await p.goto(U+'#kaart');await p.waitForSelector('#m2 canvas',{timeout:45000});
  await zoek(p,'Franz-Senn-Hütte');await p.waitForSelector('#pl .hk .wd');
  ok(naam+': weer in het kaartje van de hut',await p.locator('#pl .hk .wd button').count()===7);ok(naam+': kaartje past',await past('#pl'));
  ok(naam+': hoogte mee, één aanvraag',urls.length===1&&/elevation=2147/.test(urls[0]),urls);await foto('kaartje');
  await p.click('#pl [data-hut]');await p.waitForSelector('#hd[open] .wd');ok(naam+': weer in de gegevens',await past('#hd'));
  await p.locator('#hd .wd button').nth(6).click();await p.waitForSelector('#hd .prl, #hd .dn2');await p.waitForTimeout(2500);ok(naam+': uitleg per dag',/nulgradengrens rond 2900 m/.test(await p.innerText('#hd .wtxt')));
  await foto('gegevens');ok(naam+': niet opnieuw opgehaald',urls.length===1);await p.click('#hx');
  await p.click('#pl [data-start]');await p.waitForSelector('#dwr .wd');ok(naam+': weer bij het bewerken',/Franz-Senn/.test(await p.innerText('#dwr summary')));
  await p.locator('#pl [data-add]').first().click();await p.waitForFunction(()=>!/Franz-Senn/.test(document.querySelector('#dwr summary').innerText)&&document.querySelector('#dwr .wd'));
  ok(naam+': weer van de nieuwe hut na toevoegen',urls.length===2,urls.length);await p.locator('#dwr').scrollIntoViewIfNeeded();await foto('tocht');
  await p.click('#dwr summary');await p.waitForTimeout(100);stuk=true;await p.locator('#pl [data-add]').nth(1).click();await p.waitForTimeout(200);ok(naam+': dicht blijft dicht',!await p.evaluate(()=>document.querySelector('#dwr').open));
  await p.click('#dwr summary');await p.waitForSelector('#dwr .wo');stuk=false;await p.click('#dwr .wo');await p.waitForSelector('#dwr .wd');ok(naam+': opnieuw proberen na een storing',true)};
 await Promise.all([run('computer',{width:1280,height:900},'light'),run('telefoon',{width:375,height:800},'dark')].map(x=>x.catch(e=>ok('test liep vast',false,e.message))));
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
