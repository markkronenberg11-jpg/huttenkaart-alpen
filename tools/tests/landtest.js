// Controle van de vlaggen in de schets: een klik op een vlag laat precies dat land zien, op de kaart en vanaf een ander tabblad.
// node tools/tests/landtest.js [url van de schets] [map voor schermafbeeldingen] [computer|telefoon]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3],WIE=process.argv[4];
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let fout=0;
 const run=async(naam,opt)=>{
  const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',naam+': '+n,v?'':x);if(!v)fout++};
  const p=await (await b.newContext(opt)).newPage();p.on('pageerror',e=>ok('geen paginafout',false,e.message));
  const klik=c=>p.click(`#lnd [data-land=${c}]`),tel=!!opt.isMobile;
  // in beeld: het hele vak van het land, en zo groot mogelijk (één richting vult de ruimte binnen de marges)
  const past=c=>p.evaluate(c=>{const m=__schets.maps.m2,M=m.map,[w,s,e,n]=__schets.LAND[c][0],a=M.project([w,n]),z=M.project([e,s]),[l,r,t,o]=__schets.padK(),W=m.el.clientWidth,H=m.el.clientHeight;
   return {in:a.x>=l-1&&a.y>=t-1&&z.x<=W-r+1&&z.y<=H-o+1,vol:Math.max((z.x-a.x)/(W-l-r),(z.y-a.y)/(H-t-o)),zoom:M.getZoom()}},c);
  await p.goto(U+'#voorkeuren');await p.waitForSelector('#list h2',{timeout:45000});
  if(tel){ok('geen vlaggenrij buiten de kaart',!await p.isVisible('#lnd'));await p.evaluate(()=>{location.hash='kaart'})}else await klik('SI');
  await p.waitForFunction(()=>window.__schets?.maps?.m2?.ok,null,{timeout:45000});
  if(!tel){const r=await past('SI');ok('vlag op een ander tabblad opent de kaart op dat land',r.in&&r.vol>.98,r)}
  for(const c of ['AT','CH','IT','FR','DE','SI','LI']){await klik(c);const r=await past(c);ok(c+' precies in beeld',r.in&&r.vol>.98,r);
   if(OUT&&(c==='AT'||c==='FR')){await p.waitForFunction(()=>__schets.maps.m2.map.loaded(),null,{timeout:15000}).catch(()=>{});await p.waitForTimeout(500);await p.screenshot({path:`${OUT}/land-${naam}-${c}.png`})}}
  const kop=await p.evaluate(()=>{const B=[...document.querySelectorAll('#lnd button')].map(x=>x.getBoundingClientRect()),h=document.querySelector('header').getBoundingClientRect();
   return {n:B.length,breed:document.documentElement.scrollWidth-innerWidth,w:Math.min(...B.map(r=>r.width)),h:Math.min(...B.map(r=>r.height)),l:B[0].left,r:B[6].right-innerWidth,onder:B[0].bottom-h.bottom,zoek:document.getElementById('zk').clientWidth}});
  ok('vlaggen passen in de kop',kop.n===7&&kop.breed<=0&&kop.w>=26&&kop.h>=26&&kop.l>=0&&kop.r<=0&&kop.onder<=0&&kop.zoek>=200,kop);
  await p.click('#fo');await klik('AT');const r=await past('AT');ok('past ook met de filters open',r.in,r)};
 const T=[['computer',{viewport:{width:1280,height:720},deviceScaleFactor:2}],['tablet',{viewport:{width:820,height:1000}}],['telefoon',{viewport:{width:375,height:740},hasTouch:true,isMobile:true,deviceScaleFactor:2}]].filter(t=>!WIE||t[0]===WIE);
 await Promise.all(T.map(([n,o])=>run(n,o).catch(e=>{fout++;console.log('FOUT',n+': test liep vast',e.message)})));
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
