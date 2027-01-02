// Rekent routes tussen paren hutten uit met de padenplanner van de site (router.js), in headless Chromium.
// node tools/pipeline/reken_paren.js <paren.json: [[hutId, hutId], ...]> <uit.jsonl> [pagina's tegelijk] [url]
// Vanuit de hoofdmap, met een server: python3 -m http.server 8765. Wat al in uit.jsonl staat, wordt overgeslagen.
// Sneller: verdeel de paren per gebied over een paar bestanden en draai er een proces per bestand.
const {chromium}=require('playwright'),fs=require('fs');
const [,,IN,UIT,N=2,URL='http://localhost:8765/']=process.argv,PROXY=process.env.HTTPS_PROXY;
const H=Object.fromEntries(JSON.parse(fs.readFileSync('huts.json')).map(h=>[h.i,h]));
// dezelfde code in de pagina als routes_aanvullen.py
const JS=fs.readFileSync(__dirname+'/routes_aanvullen.py','utf8').match(/JS_LADEN = r"""([\s\S]*?)"""/)[1].replace('%s',JSON.stringify(URL));
const klaar=new Set(fs.existsSync(UIT)?fs.readFileSync(UIT,'utf8').split('\n').filter(Boolean).map(l=>{const x=JSON.parse(l);return x.a+'|'+x.b}):[]);
const open=JSON.parse(fs.readFileSync(IN)).filter(([a,b])=>!klaar.has(a+'|'+b)),t0=Date.now();let i=0,k=0;
(async()=>{const b=await chromium.launch(PROXY?{proxy:{server:PROXY,bypass:'localhost'}}:{}),ctx=await b.newContext();
 await Promise.all([...Array(+N)].map(async()=>{let p,n=0;
  while(i<open.length){
   if(n++%60===0){if(p)await p.close();p=await ctx.newPage();await p.goto(URL+'tools/');await p.evaluate(JS)} // tegelgeheugen leegmaken
   const g=open.slice(i,i+=4),r=await p.evaluate(g=>Promise.all(g.map(([a,b])=>__reken(a,b))),g.map(q=>q.map(h=>[H[h].lo,H[h].la])));
   // een netwerkfout niet bewaren: dan komt het paar de volgende keer weer aan de beurt
   g.forEach(([a,b],j)=>{const x=JSON.parse(r[j]);if(x.ok||/^(geen|ver)/.test(x.fout))fs.appendFileSync(UIT,JSON.stringify({...x,a,b})+'\n');else console.log(a,b,x.fout)});
   k+=g.length;if(k%200<4)console.log(`${k}/${open.length}  ${Math.round((Date.now()-t0)/1000)} s`)}}));
 await b.close()})();
