// Controle van de talen in de schets: vlaggetje op elke tab, wisselen heen en terug, en welke teksten nog geen vertaling hebben.
// node tools/tests/taaltest.js [url van de schets] [map voor schermafbeeldingen] [computer|telefoon]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3],WIE=process.argv[4];
// woorden die alleen in een Nederlandse zin voorkomen (niet in namen van hutten, en niet in het Duits of Engels)
const NL=/(^|[^\p{L}])(het|een|naar|niet|geen|uur|je|jij|jouw|zijn|wordt|worden|kan|kun|deze|dit|dag|dagen|hutten|tocht|tochten|langs|vanaf|tot|klik|kies|nog|voor|hoogte|onbekend|gletsjer|parkeerplaats|pad|paden|wandelen|regen|bewolkt|lopen|weg|terug)(?=$|[^\p{L}])/iu;
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let fout=0;
 const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',n,v?'':x);if(!v)fout++};
 for(const [wie,opt] of [['computer',{viewport:{width:1280,height:800}}],['telefoon',{viewport:{width:375,height:740},hasTouch:true,isMobile:true}]].filter(x=>!WIE||x[0]===WIE)){
  const p=await (await b.newContext(opt)).newPage();p.on('pageerror',e=>ok(wie+': geen paginafout',false,e.message));
  // de weerdienst is niet altijd bereikbaar: vast antwoord met alle soorten die we tonen
  await p.route('https://api.open-meteo.com/**',r=>{const t=[...Array(7)].map((_,k)=>`2027-07-0${k+1}`),v=x=>t.map((_,k)=>x[k%x.length]);r.fulfill({json:{daily:{time:t,weather_code:v([0,2,51,63,75,95,45]),temperature_2m_max:v([12,-2]),temperature_2m_min:v([3,-8]),precipitation_sum:v([0,3.2,.4]),snowfall_sum:v([0,0,2]),precipitation_probability_max:v([10,60]),wind_gusts_10m_max:v([40])},hourly:{freezing_level_height:Array(168).fill(3900)}}})});
  await p.goto(U+'#voorkeuren');await p.waitForSelector('#list h2',{timeout:45000});
  const tekst=()=>p.evaluate(()=>{const o=[document.title],w=document.createTreeWalker(document.body,5,{acceptNode:n=>n.nodeType===1&&/^(SCRIPT|STYLE)$/.test(n.nodeName)?2:1});while(w.nextNode()){const n=w.currentNode;if(n.nodeType===3)o.push(n.nodeValue);else for(const a of ['title','aria-label','placeholder','alt','label'])if(n.getAttribute(a))o.push(n.getAttribute(a))}return o.map(s=>s.replace(/\s+/g,' ').trim()).filter(Boolean)});
  const wissel=async t=>{await p.click('#tlk');await p.click(`#tlm [data-taal=${t}]`);await p.waitForTimeout(150)};
  await p.click('#tlk');ok(wie+': menu met drie talen past in beeld',await p.evaluate(()=>{const m=document.getElementById('tlm'),r=m.getBoundingClientRect(),B=[...m.querySelectorAll('button')];return B.length===3&&r.left>=0&&r.right<=innerWidth&&B.every(b=>b.scrollWidth<=b.clientWidth&&b.querySelector('svg').clientWidth>20)}));await p.keyboard.press('Escape');
  const nl=await tekst();await wissel('de');ok(wie+': Duits',(await p.textContent('h1')).startsWith('Welche'));await wissel('en');ok(wie+': Engels',(await p.textContent('h1')).startsWith('Which'));
  await wissel('nl');const t2=await tekst();ok(wie+': terug naar Nederlands geeft precies dezelfde teksten',nl.join('|')===t2.join('|'),t2.filter(x=>!nl.includes(x)).slice(0,5));
  for(const taal of ['de','en']){
   const mist=new Set(),kijk=async naam=>{await p.waitForTimeout(250);
    // de vertaler houdt zelf bij wat hij niet kende; in het Engels kijken we ook of er nog Nederlands op de pagina staat
    for(const s of [...await p.evaluate(()=>[...TAAL.mis]),...taal==='en'?await tekst():[]])if(NL.test(s)&&![...mist].some(m=>m.endsWith(': '+s)))mist.add(naam+': '+s)};
   const foto=n=>OUT?p.screenshot({path:`${OUT}/taal-${wie}-${taal}-${n}.png`}):0,ev=(f,a)=>p.evaluate(f,a);
   await p.goto(U+'#voorkeuren');await p.waitForSelector('#list h2');await wissel(taal);await kijk('vinden');await foto('vinden');
   await ev(()=>{const d=document.getElementById('d0');d.value=12;document.getElementById('d1').value=14;d.dispatchEvent(new Event('input',{bubbles:true}))});await kijk('vinden streng');
   await p.reload();await p.waitForSelector('#list h2');ok(`${wie} ${taal}: keuze blijft na herladen`,await ev(()=>TAAL.nu)===taal);
   await ev(()=>{location.hash='kaart'});await p.waitForFunction(()=>window.__schets.maps.m2?.ok,null,{timeout:45000});await kijk('kaart leeg');await foto('kaart');
   await ev(()=>document.getElementById('vlg').click());await kijk('kaartlagen');await p.keyboard.press('Escape');await ev(()=>document.getElementById('fo').click());await ev(()=>document.querySelectorAll('#fl details').forEach(d=>d.open=true));await kijk('filters');await foto('filters');await ev(()=>document.getElementById('fo').click());
   // hut kiezen, tocht maken met extra dag, punt op de kaart, parkeerplaats, opslaan
   await ev(()=>{const s=__schets;s.begin(Object.entries(s.D.huts).find(([,h])=>/Franz-Senn/.test(h.n))[0]);s.voeg(s.cands()[0]);s.voeg(s.cands().find(c=>c.l.length>1)||s.cands()[0]);s.S.po=true;s.S.own.x={0:[['r']]};s.S.own.park=[47.1,11.3];s.S.own.pkn='Parkeerplaats, betaald · 20 plekken';const k=Object.keys(s.D.doen).find(i=>s.D.huts[i]&&s.D.doen[i].t?.length&&s.D.doen[i].g<1000);window.__k=k});
   await p.click('#po').catch(()=>{});await ev(()=>{if(!__schets.S.po)document.getElementById('po').click()});await ev(()=>document.querySelectorAll('#pl details').forEach(d=>d.open=true));await p.waitForTimeout(1200);await kijk('bewerken');await foto('bewerken');
   await ev(()=>__schets.startAct(0));await kijk('activiteit');await ev(()=>document.getElementById('axb').click());
   await ev(()=>document.getElementById('psav').click());await kijk('opgeslagen');await ev(()=>document.getElementById('plst').click());await kijk('lijst');
   await ev(()=>{const x=document.createElement('button');x.dataset.hut=__k;document.body.append(x);x.click();x.remove()});await p.waitForTimeout(1500);await ev(()=>document.querySelectorAll('#hd details').forEach(d=>d.open=true));await kijk('hut');await foto('hut');await p.keyboard.press('Escape');
   await p.fill('#zk','Innsbruck');await p.waitForTimeout(1500);await kijk('zoeken');await p.keyboard.press('Enter');await kijk('plaats');
   await ev(()=>{location.hash='tocht'});await p.waitForSelector('.tkr');await kijk('overzicht lijst');
   for(const t of ['rondje-ratikon','eigen']){await ev(t=>{location.hash='tocht/'+(t==='eigen'?'eigen-'+__schets.S.tochten.at(-1).id:t)},t);await p.waitForSelector('#oi .dgb');await ev(()=>document.querySelector('[data-dk=open]')?.click());await ev(()=>{if(!document.querySelector('.pakl'))document.querySelector('[data-pak]').click()});
    for(const c of ['auto','ov']){await ev(c=>{const r=document.querySelector(`[name=car][value=${c}]`);r.checked=true;r.dispatchEvent(new Event('change',{bubbles:true}))},c);await kijk('overzicht '+t+' '+c)}
    for(const d of ['2030-07-10','2030-10-28',new Date().toISOString().slice(0,10)]){await p.fill('#rd',d);await kijk('overzicht '+t+' '+d)}await ev(()=>document.querySelector('.dgb [data-vk]').click());await kijk('gereserveerd');
    await ev(()=>dispatchEvent(new Event('beforeprint')));await kijk('print');await ev(()=>dispatchEvent(new Event('afterprint')));if(t!=='eigen')await foto('overzicht')}
   await ev(()=>{location.hash='tocht'});await p.waitForSelector('.tkr');await kijk('overzicht lijst met datum');await ev(()=>{location.hash='kaart'});await kijk('lijst op de kaart');await ev(()=>{location.hash='tocht'});await p.waitForTimeout(200);
   const zien=await ev(()=>{const r=document.getElementById('tlk').getBoundingClientRect();return r.width>=40&&r.right<=innerWidth&&document.documentElement.scrollWidth<=innerWidth});ok(`${wie} ${taal}: vlaggetje past in beeld, pagina niet te breed`,zien);
   ok(`${wie} ${taal}: alles vertaald`,!mist.size,'\n  '+[...mist].join('\n  '));
   await ev(()=>{__schets.S.tochten=[];const s=JSON.parse(localStorage.schets3);s.tochten=[];s.reis=__schets.S.reis={};s.actief=s.zien=null;localStorage.schets3=JSON.stringify(s)});await p.goto('about:blank')}
 }
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
