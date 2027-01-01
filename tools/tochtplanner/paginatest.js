// Controle van de proefpagina op computer en telefoon: node tools/tochtplanner/paginatest.js [url] [map voor schermafbeeldingen]
// Eerst: python3 -m http.server 8765 in de hoofdmap.
const {chromium,devices}=require('playwright'),U=process.argv[2]||'http://localhost:8765/proef/willekeurige-tocht/',M=process.argv[3];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let fout=0;const moet=(ok,t)=>{if(!ok){fout++;console.log('FOUT:',t)}};
 await Promise.all([['computer',{viewport:{width:1100,height:760}}],['telefoon',{...devices['iPhone 13'],deviceScaleFactor:1}]].map(async([naam,o])=>{
  const c=await b.newContext(o),p=await c.newPage();p.setDefaultTimeout(25000);p.on('pageerror',e=>moet(0,naam+': '+e.message));await p.goto(U);const m=(ok,t)=>moet(ok,naam+': '+t);
  const tussen=p.locator('button:has-text("Open the page")');if(await tussen.count())await tussen.click();
  const klaar=()=>p.waitForFunction(()=>!document.getElementById('gaan').disabled&&document.querySelector('#uit h2')),druk=async()=>{await p.click('#gaan');await klaar()},kop=()=>p.locator('#uit h2').textContent(),dagen=()=>p.locator('#uit ol li').count(),gebied=()=>p.locator('#uit .kop p').textContent();
  await klaar();m(await dagen()===5,'5 dagen bij het openen');
  const S=new Set();for(let i=0;i<5;i++){await druk();S.add((await gebied()).split('.')[0])}m(S.size>=2,'verschillende gebieden: '+[...S]);
  await p.selectOption('#waar','r:Tirol');await p.click('label:has(#rond1)');await druk();m((await kop()).startsWith('Rondje'),'rondje');m((await gebied()).startsWith('Tirol'),'regio Tirol');m(!await p.locator('#busv').isVisible(),'busvraag weg bij rondje');
  const zw=await p.evaluate(async()=>{const o={};for(const T of [3,5]){__tocht.zet({waar:'alles',rond:false,T});o[T]=[];for(let i=0;i<3;i++){await __tocht.verras();const t=__tocht.huidig;o[T].push(t?t.d.reduce((a,d)=>a+d.T,0)/t.d.length:0)}}__tocht.zet({T:3,rond:true});return o});console.log(naam,'gemiddelde T per dag bij T3 en T5:',JSON.stringify(zw,(k,v)=>typeof v==='number'?+v.toFixed(1):v));m(Math.min(...zw[5])>=3&&Math.max(...zw[3])<=3,'T5 zwaarder dan T3');
  const mis=await p.evaluate(async()=>{const o=[];for(const T of [2,3,4,5]){__tocht.zet({waar:'alles',rond:false,T});for(let i=0;i<4;i++){await __tocht.verras();if(document.querySelector('#uit h2').textContent==='Geen tocht gevonden')o.push(T)}}__tocht.zet({T:3,rond:true});return o});m(!mis.length,'hele Alpen zonder tocht bij T'+mis);
  await p.selectOption('#waar','l:FR');await druk();m((await gebied()).includes('Frankrijk'),'land Frankrijk');
  await p.selectOption('#waar','plek');await p.fill('#plaats','zermatt');await p.click('#sug button');await druk();m(/Zermatt|Geen tocht/.test(await p.locator('#uit').textContent())||(await gebied()).includes('Zwitserland'),'beginplaats Zermatt');
  await p.evaluate(()=>__tocht.map.jumpTo({center:[11.25,47.08],zoom:10}));await p.selectOption('#waar','beeld');await druk();m(await p.evaluate(()=>{const t=__tocht.huidig;return !!t&&Math.abs(t.d[0].st[0].r.L[0][0]-47.08)<.4}),'wat in beeld is');
  const nu=await p.locator('#uit ol').textContent();await druk();await p.click('#terug');m(await p.locator('#uit ol').textContent()===nu,'vorige');
  await p.click('#uit ol li:nth-child(2) button');m(await p.locator('#uit ol .aan').count()===1,'dag kiezen');
  m(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'zijwaarts schuiven');
  await p.evaluate(()=>__tocht.zet({waar:'alles',dagen:4}));await p.reload();await klaar();m(await p.locator('#dagen').textContent()==='4','eisen bewaard');
  await p.waitForFunction(()=>__tocht.map.getSource('wt-l')&&__tocht.map.queryRenderedFeatures({layers:['wt-lijn']}).length>=4,null,{timeout:25000}).catch(()=>m(0,'lijn op de kaart'));if(M)await p.screenshot({path:`${M}/p_${naam}.png`});
  await p.evaluate(()=>__tocht.zet({waar:'r:Opper-Oostenrijk',T:2,dagen:9,rond:true,min:5,max:5}));await druk();m((await kop())==='Geen tocht gevonden','geen tocht');m(await p.locator('.tips button').count()>0,'voorstellen');await c.close()}));
 await b.close();console.log(fout?fout+' fouten':'alles goed');process.exit(fout?1:0)})();
