// Controle van de proefpagina op computer en telefoon: node tools/tochtplanner/paginatest.js [map voor schermafbeeldingen]
const {chromium,devices}=require('playwright'),U='http://localhost:8765/proef/willekeurige-tocht/',M=process.argv[2];
(async()=>{const b=await chromium.launch();let fout=0;const moet=(ok,t)=>{if(!ok){fout++;console.log('FOUT:',t)}};
 await Promise.all([['computer',{viewport:{width:1280,height:850}}],['telefoon',devices['iPhone 13']]].map(async([naam,o])=>{
  const c=await b.newContext(o),p=await c.newPage();p.on('pageerror',e=>moet(0,naam+': '+e.message));await p.goto(U);
  const dagen=()=>p.locator('#uit ol li').count();moet(await dagen()===5,'5 dagen bij het openen');
  await p.click('label:has(#rond1)');await p.click('#gaan');await p.waitForTimeout(700);moet((await p.locator('#uit h2').textContent()).startsWith('Rondje'),'rondje');moet(!await p.locator('#busv').isVisible(),'busvraag weg bij rondje');
  if(M)await p.screenshot({path:`${M}/${naam}.png`,fullPage:naam==='telefoon'});
  const S=new Set();for(let i=0;i<10;i++){await p.click('#gaan');S.add(await p.locator('#uit ol').textContent())}moet(S.size>=6,'afwisseling: '+S.size+' van 10');
  const nu=await p.locator('#uit ol').textContent();await p.click('#gaan');await p.click('#terug');moet(await p.locator('#uit ol').textContent()===nu,'vorige');
  await p.click('#uit ol li:nth-child(2) button');moet(await p.locator('#uit ol .aan').count()===1,'dag kiezen');
  // de tocht op de kaart moet binnen beeld liggen
  await p.click('#uit ol li:nth-child(2) button');moet(await p.evaluate(()=>{const k=document.getElementById('kaart').getBoundingClientRect();return [...document.querySelectorAll('#lijn path')].every(e=>{const r=e.getBoundingClientRect();return r.left>=k.left-2&&r.right<=k.right+2&&r.top>=k.top-2&&r.bottom<=k.bottom+2})}),'tocht in beeld');
  moet(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'zijwaarts schuiven');
  await p.click('label:has(#rond0)');await p.click('label:has(#bus20)');await p.evaluate(()=>{__tocht.zet({T:4,dagen:4});});await p.click('#gaan');moet(await dagen()===4,'4 dagen');
  await p.reload();moet(await p.locator('#dagen').textContent()==='4','eisen bewaard');
  await p.evaluate(()=>{__tocht.zet({T:2,dagen:8,rond:true,start:'h13'})});await p.click('#gaan');moet((await p.locator('#uit h2').textContent())==='Geen tocht gevonden','geen tocht');
  if(M)await p.screenshot({path:`${M}/${naam}-geen.png`});await c.close()}));
 await b.close();console.log(fout?fout+' fouten':'alles goed');process.exit(fout?1:0)})();
