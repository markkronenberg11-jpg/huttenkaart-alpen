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
  // huttentocht: T5 is zwaarder dan T3
  m(await p.locator('label:has(#T6)').isVisible()&&!await p.locator('#grv').isVisible()&&!await p.locator('#bivv').isVisible(),'huttentocht met T6, zonder graad en bivak');
  const zw=await p.evaluate(async()=>{const o={};for(const T of [3,5]){__tocht.zet({waar:'alles',rond:false,T});o[T]=[];for(let i=0;i<3;i++){await __tocht.verras();const t=__tocht.huidig;o[T].push(t?t.z:0)}}o.b=!document.getElementById('bivv').hidden;__tocht.zet({T:3});return o});m(zw.b,'bivak bij T5');m(Math.min(...zw[5])>Math.max(...zw[3]),'T5 zwaarder dan T3');
  // combinatie en bergbeklimmen
  const tik=i=>p.click(`label:has(#${i})`),soort=async(s,n)=>{for(let i=0;i<n;i++){await druk();const r=await p.evaluate(()=>{const t=__tocht.huidig,E=__tocht.E;return t&&{n:t.toppen.length,g:t.toppen.map(x=>x.g[0]),la:t.d[0].st[0].r.L[0][0],h:new Set(t.hutten).size,T:Math.max(...t.d.map(d=>d.top?0:d.T)),w:!!document.getElementById('alpien'),b:!!document.getElementById('bron'),E:{...E}}});m(r,s+' zonder tocht');if(!r)continue;
    m(r.n===(s==='berg'?r.E.dagen-2:r.E.toppen)&&r.g.includes(r.E.graad)&&r.w&&r.b,s+': toppen, graad, waarschuwing en bron '+JSON.stringify(r));if(s==='berg')m(r.h===1,'vaste hut');else m(r.T<=r.E.T,'looproute te zwaar');if(r.E.bg)m((r.la>45.4)===(r.E.bg===1),'verkeerd gebied')}};
  await tik('s-combi');await soort('combi',3);if(M)await p.screenshot({path:`${M}/combi_${naam}.png`,fullPage:naam==='telefoon'});await tik('bg2');await tik('g-A');await p.click('#plus1');await soort('combi',2);
  await tik('s-berg');m(!await p.locator('#urenv').isVisible()&&!await p.locator('#Tv').isVisible(),'bergbeklimmen zonder T en uren');await soort('berg',2);await tik('bg1');await tik('g-P');await p.click('#min1');await p.click('#min1');await soort('berg',2);
  await p.waitForFunction(()=>__tocht.map.getLayer('wt-cc')&&__tocht.map.queryRenderedFeatures({layers:['wt-cc']}).length>0,null,{timeout:25000}).catch(()=>m(0,'paarse stukken van de tocht'));m(await p.evaluate(()=>!__tocht.map.getSource('cc')),'geen andere paarse lijnen');if(M)await p.screenshot({path:`${M}/berg_${naam}.png`});
  await p.evaluate(()=>__tocht.zet({T:6,soort:'combi'}));await tik('s-hut');m(await p.evaluate(()=>__tocht.E.T===6&&__tocht.E.gl&&!document.getElementById('bivv').hidden),'terug naar huttentocht');await p.evaluate(()=>__tocht.zet({T:3,rond:true,dagen:5}));
  const mis=await p.evaluate(async()=>{const o=[];for(const T of [2,3,4,5,6]){__tocht.zet({waar:'alles',rond:false,T});for(let i=0;i<4;i++){await __tocht.verras();if(document.querySelector('#uit h2').textContent==='Geen tocht gevonden')o.push(T)}}__tocht.zet({T:3,rond:true});return o});m(!mis.length,'hele Alpen zonder tocht bij T'+mis);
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
