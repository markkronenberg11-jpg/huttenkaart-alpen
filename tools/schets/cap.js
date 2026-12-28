// Rekent de tochten door en maakt kaartbeelden met de echte site (python3 -m http.server 8765).
// Draaien vanuit de hoofdmap: node tools/schets/cap.js A 0 1 2 (letter van de uitvoer, tochtnummers, 99 = overzicht)
const {chromium}=require('playwright'),fs=require('fs');
const B='./',W='/tmp/w/schets/';const C=JSON.parse(fs.readFileSync(B+'classics.json'));
const X=[
['Rondje Rätikon','Van hut naar hut rond de Sulzfluh en de Drei Türme, op de grens van Zwitserland en Vorarlberg.','w135931766|w187162092|w899432807|w178691836|w135931766'],
['Rondje Widderstein','Over de graatpaden tussen het Kleinwalsertal en de Allgäuer Alpen.','w101963413|w75465648|w38431259|w75472593|w101963413'],
['Rondje Mont Thabor','Drie dagen op de grens van Frankrijk en Italië, langs hoge meren en brede cols.','n1331256236|w243644031|w120461411|n1331256236'],
['Rondje Loriaz','Korte dagen boven Vallorcine, met uitzicht op het Mont Blanc-massief.','w245332356|w63751581|w97318708|w245332356'],
['Rondje Argentera','Zuidelijke Alpen op de grens van Frankrijk en Piëmont, rond het Argentera-massief.','w115740095|w75614681|w152013782|w115740095'],
['Rondje Tappenkarsee','Salzburgerland: rustige bergpaden, met de start bij een groot bergmeer.','w129099296|w168866551|w200305337|w129099296'],
['Rondje Valsesia','Piëmont: groene dalen en almen onder de Monte Rosa.','n2098015376|n2187349647|w152021994|n2098015376'],
['Rondje Laghi Gemelli','Lombardije: van stuwmeer naar stuwmeer in de Bergamasker Alpen.','w236289501|w71261250|w810064197|w236289501'],
['Rondje Koralpe','Karinthië en Stiermarken: ronde, open bergruggen en korte dagen.','w104335331|w222786307|w44480020|w104335331'],
['Rondje Krimmler Tauern','Langs de dalen en de gletsjerranden achter de Krimmler watervallen.','n9917669519|w25441374|w256335980|n9917669519']];
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage({viewport:{width:1200,height:800},deviceScaleFactor:1.35});
await pg.route('http://localhost:8765/',r=>{let h=fs.readFileSync(B+'index.html','utf8');
 h=h.replace('function tourEnter(fit)',`window.__tl=async t=>{tour=splitT(t);const r=await tourLegs();return {err:r.err,L:r.L.map(x=>({a:x.a.i,b:x.b.i,km:x.km,up:x.up,dn:x.dn,t:x.t,T:x.T,gl:x.r.gl?1:0,vf:x.r.vf?1:0,g:x.g,p:x.p}))}};window.__rdy=()=>R.length&&CL.length;\nfunction tourEnter(fit)`);
 r.fulfill({body:h,contentType:'text/html'})});
await pg.goto('http://localhost:8765/');await pg.waitForFunction(()=>window.__rdy&&__rdy(),null,{timeout:90000});
const out=[];
for(const [n,d,t,cl] of [...C.map(c=>[c.n,c.d,c.t,1]),...X]){const r=await pg.evaluate(t=>__tl(t),t);
 console.log(n,r.err||'',r.L.length,r.L.map(x=>x.t.toFixed(1)+'/T'+x.T+(x.gl?'g':'')+(x.vf?'v':'')).join(' '));out.push({n,d,t,cl:cl||0,L:r.L})}
const JF=W+'cap'+process.argv[2]+'.json',sel=process.argv.slice(3).map(Number);fs.writeFileSync(W+'tours.json',JSON.stringify(out));const bbs={};
await pg.evaluate(()=>{const m=__map;for(const l of m.getStyle().layers)if(['routes','sel','huts','tour','peaks','climb'].includes(l.source)||/^o-(path|track|ferrata)/.test(l.id))m.setLayoutProperty(l.id,'visibility','none');
 const s=document.createElement('style');s.textContent='header,.maplibregl-control-container,#legend,#load,aside{display:none!important}body{grid-template-rows:1fr!important}';document.head.append(s);m.setMinZoom(3);m.setMaxBounds(null);m.resize()});
const shot=async(f)=>{await pg.waitForTimeout(500);await pg.evaluate(()=>new Promise(r=>{if(__map.loaded()&&__map.areTilesLoaded())return r();__map.once('idle',r);setTimeout(r,14000)}));await pg.waitForTimeout(500);await pg.screenshot({path:f});return pg.evaluate(()=>{const b=__map.getBounds();return [b.getWest(),b.getSouth(),b.getEast(),b.getNorth()]})};
for(const i of sel){if(i>=out.length)continue;const G=out[i].L.flatMap(x=>x.g);const la=G.map(g=>g[0]),lo=G.map(g=>g[1]);
 await pg.evaluate(b=>__map.fitBounds(b,{padding:150,maxZoom:12.3,duration:0}),[[Math.min(...lo),Math.min(...la)],[Math.max(...lo),Math.max(...la)]]);
 bbs[i]=await shot(W+'d'+i+'.png');console.log(i,JSON.stringify(bbs[i]));fs.writeFileSync(JF,JSON.stringify(bbs))}
if(!sel.includes(99)){await b.close();return}
await pg.setViewportSize({width:1700,height:980});
await pg.evaluate(()=>{__map.resize();__map.fitBounds([[4.9,43.5],[16.7,48.4]],{duration:0,padding:0})});
const ov=await shot(W+'ov.png');console.log('ov',ov);
bbs.ov=ov;fs.writeFileSync(JF,JSON.stringify(bbs));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
