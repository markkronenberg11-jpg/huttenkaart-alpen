// Controle van het weerbericht in het hutpaneel, met nagebootste antwoorden van Open-Meteo.
// node tools/tests/weertest.js [url] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/',OUT=process.argv[3];
const HUT='w84547654';
const dagen=[...Array(7)].map((_,k)=>`2027-01-0${k+1}`);
const goed={daily:{time:dagen,weather_code:[0,2,3,71,75,95,61],temperature_2m_max:[-0.3,1.6,-2,-5,-12.4,3,4],temperature_2m_min:[-9,-7.5,-8,-11,-18.6,-2,0],precipitation_sum:[0,0,0.3,4,22,8,11.6],snowfall_sum:[0,0,0,2.8,24.5,0,0],precipitation_probability_max:[0,5,25,80,98,60,null],wind_gusts_10m_max:[20,31,40,55,88,62,35]},hourly:{freezing_level_height:[...Array(168)].map((_,k)=>k<144?1000+k*10+(k>=120?70:0):null)}};
(async()=>{
 const b=await chromium.launch();let fout=0;
 const ok=(n,v)=>{console.log(v?'goed':'FOUT',n);if(!v)fout++};
 for(const [naam,vp,schema] of [['breed',{width:1280,height:900},'light'],['telefoon',{width:375,height:800},'dark']]){
  const p=await b.newPage({viewport:vp,colorScheme:schema,deviceScaleFactor:2});
  let modus=naam==='breed'?'stuk':'goed',urls=[];
  const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('https://api.open-meteo.com/**',r=>{urls.push(r.request().url());return modus==='stuk'?r.fulfill({status:429,json:{error:true}}):r.fulfill({json:goed,headers:{'access-control-allow-origin':'*'}})});
  await p.goto(U+'#'+HUT);
  await p.waitForSelector('#weer',{timeout:90000});
  if(modus==='stuk'){await p.waitForSelector('#weer .wo');ok('melding bij storing',/niet beschikbaar/.test(await p.innerText('#weer')));modus='goed';await p.click('#weer .wo')}
  await p.waitForSelector('#weer .wd');
  ok(naam+': 7 dagen',await p.locator('.wd button').count()===7);
  ok(naam+': hoogte van de hut mee',urls[0].includes('elevation=2147'));
  ok(naam+': geen -0',!/-0°/.test(await p.innerText('#weer')));
  await p.locator('.wd button').nth(4).click();
  const t=await p.innerText('.wtxt');console.log('  ',t);
  ok(naam+': uitleg bij dag',/zware sneeuwval, 25 cm verse sneeuw, 98% kans op neerslag, windstoten tot 88 km\/u, de hele dag vorst\.$/.test(t));
  await p.locator('.wd button').nth(5).click();
  ok(naam+': nulgradengrens boven de hut',/nulgradengrens rond 2400 m/.test(await p.innerText('.wtxt')));
  await p.locator('.wd button').nth(1).click();
  ok(naam+': geen nulgradengrens onder de hut',!/nulgraden|vorst/.test(await p.innerText('.wtxt')));
  await p.locator('.wd button').nth(6).click();
  ok(naam+': ontbrekende waarden weggelaten',!/null|NaN|undefined|nulgraden/.test(await p.innerText('#weer')));
  ok(naam+': past in de breedte',await p.evaluate(()=>[...document.querySelectorAll('.wd button')].every(x=>x.scrollWidth<=x.clientWidth)&&document.querySelector('aside').scrollWidth<=document.querySelector('aside').clientWidth));
  await p.locator('.wd button').nth(4).click();
  if(OUT){await p.locator('#weer').scrollIntoViewIfNeeded();await p.screenshot({path:`${OUT}/weer-${naam}.png`})}
  const n=urls.length;await p.click('#close');await p.fill('#q','Franz-Senn-Hütte');await p.press('#q','Enter');await p.waitForSelector('#weer .wd [aria-pressed=true]');ok(naam+': gekozen dag onthouden',await p.locator('.wd button').nth(4).getAttribute('aria-pressed')==='true');
  ok(naam+': tweede keer uit het geheugen',urls.length===n);
  ok(naam+': geen fouten in de pagina',!errs.length);if(errs.length)console.log(errs);
  await p.close();
 }
 await b.close();process.exit(fout?1:0)})();
