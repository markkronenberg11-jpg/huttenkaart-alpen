// Parkeerplaatsen: laden pas bij inzoomen, P op de kaart, klik geeft uitleg en start een route, filter zet ze uit.
// node tools/tests/parktest.js [url] [map voor schermafbeeldingen] [computer|telefoon]
const {chromium}=require('playwright');
(async()=>{const url=process.argv[2]||'http://localhost:8765/',dir=process.argv[3];let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok  ':'FOUT',n,x)};
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const run=async(naam,o)=>{const pg=await (await b.newContext(o)).newPage();let geladen=0;pg.on('pageerror',e=>ok(naam+' geen paginafout',false,e.message));pg.on('crash',()=>ok(naam+' pagina vastgelopen',false));pg.on('request',r=>{if(r.url().includes('parking.json'))geladen++});
 await pg.goto(url);await pg.waitForFunction(()=>window.__map&&document.querySelectorAll('#names option').length>1000,null,{timeout:60000});
 ok(naam+' nog niet geladen bij de start',geladen===0);
 const view=async(z,c=[11.325,47.108])=>{await pg.evaluate(([c,z])=>{__map.jumpTo({center:c,zoom:z})},[c,z]);for(let i=0;i<25;i++){await pg.waitForTimeout(1000);if(await n()>0)break}await pg.waitForTimeout(1500)};
 const n=()=>pg.evaluate(()=>__map.queryRenderedFeatures({layers:['pkg','pkg-r']}).length);const shot=x=>dir?pg.screenshot({path:`${dir}/p-${naam}-${x}.png`}):0;
 await view(11.5);ok(naam+' P bij z11,5',await n()>0,await n());await shot('z11');await view(14,[11.308,47.109]);ok(naam+' P bij z14',await n()>0,await n());
 const q=await pg.evaluate(()=>{const r=__map.getCanvas().getBoundingClientRect();return __map.queryRenderedFeatures({layers:['pkg','pkg-r']}).map(f=>{const p=__map.project(f.geometry.coordinates);return [p.x+r.left,p.y+r.top]}).filter(([x,y])=>document.elementFromPoint(x,y)?.classList.contains('maplibregl-canvas')&&y>r.top+90&&x>120&&x<r.right-120).filter(([x,y])=>!__map.queryRenderedFeatures([[x-r.left-8,y-r.top-8],[x-r.left+8,y-r.top+8]],{layers:['huts','peaks']}).length)[0]});
 if(o.hasTouch)await pg.touchscreen.tap(...q);else await pg.mouse.click(...q);await pg.waitForTimeout(800);
 const t=await pg.locator('.maplibregl-popup:has(.pgo)').innerText();ok(naam+' uitleg',/onbekend|betaald|gratis/.test(t),t.replace(/\n/g,' '));await shot('klik');
 await pg.locator('.pgo').click();await pg.waitForFunction(()=>location.hash.startsWith('#tocht=@'),null,{timeout:15000}).then(()=>ok(naam+' route vanaf parkeerplaats',true),()=>ok(naam+' route vanaf parkeerplaats',false));
 await pg.evaluate(()=>{const c=document.getElementById('fk');c.checked=false;c.dispatchEvent(new Event('change',{bubbles:true}))});await pg.waitForTimeout(1500);ok(naam+' filter uit',await n()===0);};
const wie=process.argv[4];await Promise.all([wie!=='telefoon'&&run('computer',{viewport:{width:1280,height:900},deviceScaleFactor:1}),wie!=='computer'&&run('telefoon',{viewport:{width:390,height:844},hasTouch:true,isMobile:true})]);
await b.close();console.log(bad?bad+' fout':'alles goed');process.exit(bad?1:0)})();
