// Controle van 3D in de schets: hutten en tochten liggen op het terrein, zijn aanklikbaar, en na uitzetten is alles weer zoals het was.
// node tools/tests/drietest.js [url van de schets] [map voor schermafbeeldingen] [computer|telefoon]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3],WIE=process.argv[4];
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let fout=0;
 const run=async(naam,opt)=>{
  const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',naam+': '+n,v?'':x);if(!v)fout++};
  const p=await (await b.newContext(opt)).newPage();p.on('pageerror',e=>ok('geen paginafout',false,e.message));
  const stil=(max=12000)=>p.evaluate(max=>new Promise(r=>{const M=__schets.maps.m2.map,t=Date.now(),f=()=>{if(Date.now()-t>max||!M.isMoving()&&M.loaded())setTimeout(r,300);else setTimeout(f,100)};setTimeout(f,300)}),max);
  const foto=x=>OUT?p.screenshot({path:`${OUT}/3d-${naam}-${x}.png`}):0,ev=(f,a)=>p.evaluate(f,a);
  await p.goto(U+'#kaart');await p.waitForFunction(()=>window.__schets?.maps?.m2?.ok&&__schets.D,null,{timeout:45000});
  const volg=()=>ev(()=>__schets.maps.m2.map.getStyle().layers.map(l=>l.id).join()),voor=await volg();
  ok('begint plat, zonder hoogtedata voor 3D',await ev(()=>!__schets.maps.m2.d3&&!Object.keys(__schets.maps.m2.map.style.sourceCaches.dem3d._tiles).length));
  // een tocht van twee hutten vanaf de Franz-Senn-Hütte
  await ev(()=>{const s=__schets;s.begin(Object.entries(s.D.huts).find(([,h])=>/Franz-Senn/.test(h.n))[0]);s.voeg(s.cands().find(c=>c.l.length===1));s.S.po=false;const M=s.maps.m2.map,h=s.D.huts[s.S.own.start];M.jumpTo({center:[h.lo,h.la],zoom:11.3})});
  await p.click('#vlg');ok('menu past in beeld',await ev(()=>{const r=document.getElementById('lgm').getBoundingClientRect();return r.left>=0&&r.top>=0&&r.bottom<=innerHeight&&r.right<=innerWidth}));
  await p.locator('#v3d').check();await p.waitForTimeout(300);if(OUT)await foto('menu');await p.keyboard.press('Escape');await stil(20000);
  const s=await ev(()=>{const m=__schets.maps.m2,M=m.map,W=m.el.clientWidth,H=m.el.clientHeight;let af=0,n=0;for(const h of Object.values(__schets.D.huts)){if(!h.q)continue;const a=m.px(h.q);if(!(a[0]>0&&a[1]>0&&a[0]<W&&a[1]<H))continue;const q=M.project([h.lo,h.la]);n++;af=Math.max(af,Math.hypot(a[0]-q.x,a[1]-q.y))}
   const h=__schets.D.huts[__schets.S.own.start],a=m.px(h.q);return {af,n,mid:Math.hypot(a[0]-W/2,a[1]-H/2),pitch:M.getPitch(),hoog:M.terrain&&m.d3.hoog(...m.d3.cam),groepen:M.painter.renderToTexture._stacks.length,lijnen:m.d3.lg.length}});
  ok('gekanteld',Math.abs(s.pitch-60)<1,s.pitch);ok('het midden blijft staan',s.mid<60,s.mid);ok('er is hoogte',s.hoog>1000,s.hoog);ok('hutten op het terrein (zelfde plek als MapLibre)',s.n>2&&s.af<1,s);
  ok('tocht als lijn op het terrein',s.lijnen>0,s.lijnen);ok('één groep lagen over het terrein',s.groepen===1,s.groepen);await foto('tocht');
  // een keuze aanklikken: de hut komt in de tocht. Hutten achter een berg doen niet mee.
  const doel=await ev(()=>{const s=__schets,m=s.maps.m2,r=m.el.getBoundingClientRect();for(const c of s.cands()){if(c.l.length>1)continue;const a=m.px(s.D.huts[c.b].q);if(!m.ziet(s.D.huts[c.b].q))continue;const x=a[0]+r.left,y=a[1]+r.top;if(document.elementFromPoint(x,y)===m.c)return {x,y,n:s.S.own.plan.length}}return null});
  ok('er is een keuze in beeld',!!doel);if(doel){if(opt.hasTouch)await p.touchscreen.tap(doel.x,doel.y);else await p.mouse.click(doel.x,doel.y);await p.waitForTimeout(800);ok('hut aanklikken voegt hem toe',await ev(n=>__schets.S.own.plan.length===n+1,doel.n))}
  ok('hutten achter een berg staan er niet',await ev(()=>{const m=__schets.maps.m2,E=Object.entries(__schets.D.huts),alle=m.d3.hutten(E,()=>true,()=>true).length,zicht=m.d3.hutten(E,()=>true,()=>false).length;return zicht>0&&zicht<alle}));
  if(!opt.hasTouch){ // rechts slepen draait, het kompas zet het noorden weer boven
   const r=await p.locator('#m2').boundingBox(),x=r.x+r.width/2,y=r.y+r.height/2,b0=await ev(()=>__schets.maps.m2.map.getBearing());
   await p.mouse.move(x,y);await p.mouse.down({button:'right'});await p.mouse.move(x+60,y,{steps:3});await p.mouse.move(x+120,y,{steps:3});await p.mouse.up({button:'right'});await stil(6000);
   ok('rechts slepen draait de kaart',Math.abs(await ev(()=>__schets.maps.m2.map.getBearing())-b0)>5)}
  await p.click('#vkp');await p.waitForFunction(()=>!__schets.maps.m2.map.isMoving()&&Math.abs(__schets.maps.m2.map.getBearing())<.1,null,{timeout:8000}).then(()=>ok('kompas: noorden boven',true),()=>ok('kompas: noorden boven',false));
  await p.click('#vlg');await p.locator('#v3d').uncheck();await p.keyboard.press('Escape');await p.waitForFunction(()=>!__schets.maps.m2.d3,null,{timeout:8000}).catch(()=>{});
  ok('uit: weer plat, zonder resten',await ev(()=>{const m=__schets.maps.m2,M=m.map;return !m.d3&&!M.getPitch()&&!M.getBearing()&&!M.terrain&&!M.getSource('d3l')&&document.getElementById('vkp').hidden}));
  ok('uit: lagen in de oude volgorde',await volg()===voor);
  ok('uit: hutten op hun plek',await ev(()=>{const s=__schets,m=s.maps.m2,h=s.D.huts[s.S.own.start],a=m.px(h.q),q=m.map.project([h.lo,h.la]);return Math.hypot(a[0]-q.x,a[1]-q.y)<1}));await foto('uit')};
 const T=[['computer',{viewport:{width:1000,height:700},deviceScaleFactor:1}],['telefoon',{viewport:{width:375,height:700},hasTouch:true,isMobile:true,deviceScaleFactor:1}]].filter(t=>!WIE||t[0]===WIE);
 for(const [n,o] of T)await run(n,o).catch(e=>{fout++;console.log('FOUT',n+': test liep vast',e.message)});
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
