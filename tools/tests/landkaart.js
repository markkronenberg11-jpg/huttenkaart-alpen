// Controle van de vlaggen op de echte kaart: een klik op een vlag laat precies dat land zien. (De schets: landtest.js.)
// node tools/tests/landkaart.js [url van de kaart] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/',OUT=process.argv[3];
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],...(process.env.HTTPS_PROXY&&!/localhost/.test(U)?{proxy:{server:process.env.HTTPS_PROXY}}:{})});let fout=0;
 const run=async(naam,opt)=>{
  const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',naam+': '+n,v?'':x);if(!v)fout++};
  const p=await (await b.newContext({...opt,reducedMotion:'reduce'})).newPage();p.on('pageerror',e=>ok('geen paginafout',false,e.message));
  await p.goto(U);await p.waitForFunction(()=>/hutten/.test(document.getElementById('stat').textContent),null,{timeout:45000});
  const V={AT:[9.53,46.37,17.16,49.02],CH:[5.96,45.82,10.49,47.81],IT:[6.6,43.8,13.95,47.1],FR:[5.3,43.6,7.75,46.45],DE:[9.9,47.25,13.1,47.85],SI:[13.37,45.42,16.61,46.88],LI:[9.47,47.04,9.64,47.28]};
  const klik=async c=>{await p.click(`#lnd [data-land=${c}]`);await p.waitForFunction(()=>!__map.isMoving(),null,{timeout:10000});
   return p.evaluate(([w,s,e,n])=>{const a=__map.project([w,n]),z=__map.project([e,s]),c=__map.getContainer(),W=c.clientWidth,H=c.clientHeight;return {in:a.x>=0&&a.y>=0&&z.x<=W&&z.y<=H,vol:Math.max((z.x-a.x)/W,(z.y-a.y)/H),zoom:__map.getZoom()}},V[c])};
  for(const c in V){const r=await klik(c);ok(c+' precies in beeld',r.in&&r.vol>.8,r);
   if(OUT&&(c==='AT'||c==='FR')){await p.waitForFunction(()=>__map.loaded(),null,{timeout:15000}).catch(()=>{});await p.screenshot({path:`${OUT}/echt-${naam}-${c}.png`})}}
  ok('kop past',await p.evaluate(()=>{const B=[...document.querySelectorAll('#lnd button')].map(x=>x.getBoundingClientRect()),h=document.querySelector('header').getBoundingClientRect();return B.length===7&&document.documentElement.scrollWidth<=innerWidth&&B.every((r,i)=>r.width>=30&&r.height>=36&&r.right<=innerWidth&&r.bottom<=h.bottom&&(!i||r.left>=B[i-1].right-.5))}));
  await p.click('#fbtn');const r=await klik('CH');ok('past ook met een paneel open',r.in,r)};
 await Promise.all([['computer',{viewport:{width:1280,height:720}}],['tablet',{viewport:{width:900,height:900}}],['telefoon',{viewport:{width:375,height:740},hasTouch:true,isMobile:true,deviceScaleFactor:1}]].map(([n,o])=>run(n,o).catch(e=>{fout++;console.log('FOUT',n+': test liep vast',e.message)})));
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})();
