// Render JS-heavy hut sites, collect text of homepage and price pages. Input: JSON list [{i,w}], output: jsonl
const {chromium}=require('playwright');const fs=require('fs');
const [,,inF,outF]=process.argv;const L=JSON.parse(fs.readFileSync(inF));
const PK=/preis|tarif|prezz|prix|price|rates|kosten|costi|listino|gebühr|übernacht|uebernacht|pernott|nuitée|nuitee|overnight|sleep|schlafen|dormire|dormir|booking|buchen|prenot|réserv|reserv|info/i;
const STRONG=/preis|tarif|prezz|prix|price|rates|kosten|costi|listino|gebühr/i;
(async()=>{
 const b=await chromium.launch({args:['--no-sandbox']});
 const ctx=await b.newContext({userAgent:'Mozilla/5.0 (compatible; hut-map-builder/0.1; personal project)',ignoreHTTPSErrors:false});
 await ctx.route('**/*',r=>{const t=r.request().resourceType();return ['image','media','font'].includes(t)?r.abort():r.continue()});
 const out=fs.createWriteStream(outF,{flags:'a'});let idx=0,done=0;
 async function grab(pg,url){
  try{await pg.goto(url,{waitUntil:'domcontentloaded',timeout:25000});}catch(e){return null}
  await pg.waitForTimeout(2500);
  try{return await pg.evaluate(()=>{
   const links=[...document.querySelectorAll('a[href]')].map(a=>[a.href.split('#')[0],(a.innerText||a.title||'').trim().slice(0,80)]);
   for(const f of document.querySelectorAll('iframe[src]'))links.push([f.src,'frame']);
   return {u:location.href,t:(document.body?document.body.innerText:'').slice(0,60000),links}})}catch(e){return null}
 }
 async function worker(){
  const pg=await ctx.newPage();
  while(idx<L.length){const h=L[idx++];const res={i:h.i,w:h.w,pages:[],pdfs:[],rendered:1};
   try{
    const r=await grab(pg,h.w);
    if(!r){res.fail=1}else{
     res.pages.push({u:r.u,t:r.t});
     let dom;try{dom=new URL(r.u).hostname.replace(/^www\./,'')}catch(e){dom=''}
     const seen=new Set([r.u,h.w]);
     const score=(lu,lt)=>{let s=(STRONG.test(lt)?4:PK.test(lt)?2:0)+(STRONG.test(lu)?3:PK.test(lu)?1:0);return s};
     let cand=r.links.filter(([lu])=>lu.startsWith('http')).map(([lu,lt])=>{let same=false;try{same=new URL(lu).hostname.includes(dom)}catch(e){}return [lu,lt,same]})
       .filter(([lu,lt,same])=>(same||/\.pdf($|\?)/i.test(lu))&&!seen.has(lu)).map(([lu,lt])=>[score(lu,lt)+(/\.pdf/i.test(lu)?1:0),lu]).filter(x=>x[0]>0)
       .sort((a,b)=>b[0]-a[0]);
     cand=[...new Map(cand.map(x=>[x[1],x])).values()].slice(0,4);
     for(const [,lu] of cand){seen.add(lu);
      if(/\.pdf($|\?)/i.test(lu)){res.pdfs.push(lu);continue}
      const r2=await grab(pg,lu);if(!r2)continue;res.pages.push({u:r2.u,t:r2.t,pk:1});
      for(const [lu3,lt3] of r2.links){if(/\.pdf($|\?)/i.test(lu3)&&(STRONG.test(lu3)||STRONG.test(lt3))&&!seen.has(lu3)&&res.pdfs.length<3){seen.add(lu3);res.pdfs.push(lu3)}}
     }}
   }catch(e){res.fail=1}
   out.write(JSON.stringify(res)+'\n');done++;if(done%25==0)console.log(done);
  }
  await pg.close();
 }
 await Promise.all(Array.from({length:6},worker));out.end();await b.close();console.log('RENDERDONE');
})();
