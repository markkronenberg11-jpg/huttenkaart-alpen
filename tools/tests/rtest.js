// Vrije routes: klik een plek, klik een hut, sleep de lijn, haal het punt weg, stap terug, delen, telefoon.
// node tools/tests/rtest.js [url] [map voor schermafbeeldingen]
const {chromium}=require('playwright');
(async()=>{const url=process.argv[2]||'http://localhost:8765/',dir=process.argv[3];
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok  ':'FOUT',n,x)};
const NEU=[11.3085,47.1105],HUT=[11.31083,47.04324];
const open=async o=>{const c=await b.newContext(o),pg=await c.newPage();pg.on('pageerror',e=>ok('geen paginafout',false,e.message));
 await pg.goto(url);await pg.waitForFunction(()=>window.__map&&/hutten/i.test(document.getElementById('stat').textContent)&&document.querySelectorAll('#names option').length>1000,null,{timeout:60000});return pg};
const view=async(pg,c,z)=>{await pg.evaluate(([c,z])=>{__map.jumpTo({center:c,zoom:z,pitch:0,bearing:0})},[c,z]);await pg.waitForTimeout(3500)};
const at=async(pg,ll)=>pg.evaluate(ll=>{const p=__map.project(ll),r=__map.getCanvas().getBoundingClientRect();return [p.x+r.left,p.y+r.top]},ll);
const code=pg=>pg.evaluate(()=>decodeURIComponent(location.hash.replace('#tocht=','')).split('|').filter(x=>x));
const sum=pg=>pg.locator('.tsum').innerText().then(t=>t.replace(/\n/g,' '),()=>'-');
const waitN=async(pg,n)=>{for(let i=0;i<60;i++){if((await code(pg)).length===n)break;await pg.waitForTimeout(500)}await pg.waitForTimeout(700);return (await code(pg)).length===n};
const shot=(pg,n)=>dir?pg.screenshot({path:dir+'/'+n+'.png'}):null;
const pg=await open({viewport:{width:1280,height:900},deviceScaleFactor:2});
await view(pg,[11.36,47.077],11.1);
await pg.mouse.click(...await at(pg,NEU));await pg.waitForTimeout(500);ok('knop Route vanaf hier',await pg.locator('.pgo').count()===1);await shot(pg,'1-klik');
await pg.locator('.pgo').click();ok('startpunt',await waitN(pg,1));
await pg.mouse.click(...await at(pg,HUT));ok('route naar de hut',await waitN(pg,2),await sum(pg));
ok('hoogteprofiel getekend',await pg.locator('#tour #pf path').count()>0);const t0=await code(pg),s0=await sum(pg);ok('naam van het dorp',/Neustift/.test(await pg.locator('.tl').innerText()));await pg.waitForTimeout(1500);await shot(pg,'2-route');
// slepen vanaf het midden van de lijn
const line=await pg.evaluate(()=>{const f=__map.getSource('tour')._data;const d=f.geojson||f;const g=d.features[0].geometry.coordinates;return g[Math.floor(g.length*.45)]});
const [x,y]=await at(pg,line);const c0=await pg.evaluate(()=>__map.getCenter().toArray());
const drag=async(q,n)=>{await pg.mouse.move(x,y);await pg.mouse.down();for(let i=1;i<=10;i++)await pg.mouse.move(x+(q[0]-x)*i/10,y+(q[1]-y)*i/10);await pg.waitForTimeout(300);if(n)await shot(pg,n);await pg.mouse.up()};
await drag(await at(pg,[11.285,47.06]));await pg.waitForTimeout(3000);ok('slepen waar geen pad is: route blijft',(await code(pg)).join()===t0.join(),await pg.locator('.tmsg').innerText().catch(()=>'-'));
await drag(await at(pg,[11.3205,47.0925]),'3-slepen');
ok('slepen voegt punt toe',await waitN(pg,3),await sum(pg));await shot(pg,'4-aangepast');const t1=await code(pg);
ok('hut blijft bestemming',t1[2]===t0[1]&&t1[1][0]==='@');ok('kaart is niet verschoven',JSON.stringify(c0)===JSON.stringify(await pg.evaluate(()=>__map.getCenter().toArray())));
ok('één etappe in de lijst',await pg.locator('.tl .to').count()===1);
const v=t1[1].slice(1).split(',').map(Number);await pg.mouse.click(...await at(pg,[v[1],v[0]]));ok('klik haalt punt weg',await waitN(pg,2)&&(await sum(pg))===s0);
await pg.locator('#tundo').click();ok('stap terug',await waitN(pg,3)&&(await code(pg)).join()===t1.join());
const link=await pg.evaluate(()=>location.href);
const p2=await (await b.newContext({viewport:{width:1280,height:900}})).newPage();await p2.goto(link);await p2.waitForSelector('.tsum',{timeout:60000});ok('gedeelde link geeft dezelfde route',(await sum(p2))===(await sum(pg)),await sum(p2));
// snel twee keer klikken: geen klik verloren
await pg.locator('#tclear').click();ok('opnieuw',await waitN(pg,0));
await pg.mouse.click(...await at(pg,[11.36,47.13]));await pg.mouse.click(...await at(pg,NEU));ok('twee snelle klikken',await waitN(pg,2),await sum(pg));
// mislukte bestemming (te ver) laat de route staan
const keep=(await code(pg)).join();await view(pg,[11.0,47.5],9);await pg.mouse.click(400,300);await pg.waitForTimeout(5000);ok('te ver: route blijft staan',(await code(pg)).join()===keep,(await pg.locator('.tmsg').innerText().catch(()=>'-')));
// standaardroutes blijven werken
await pg.evaluate(()=>{location.hash='x'});
// telefoon
const m=await open({viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:2});
await view(m,[11.31,47.06],10.6);await m.touchscreen.tap(...await at(m,NEU));await m.waitForTimeout(1500);await shot(m,'5-telefoon-tik');await m.locator('.pgo').tap({timeout:8000});ok('telefoon: startpunt',await waitN(m,1));await shot(m,'5-telefoon-start');
await m.touchscreen.tap(...await at(m,HUT));ok('telefoon: route',await waitN(m,2),await sum(m));await shot(m,'6-telefoon-route');
// telefoon: tik op de lijn geeft een wit punt, dat je met je vinger versleept
await view(m,[11.33,47.075],12);const ml=await m.evaluate(()=>{const f=__map.getSource('tour')._data;const g=(f.geojson||f).features[0].geometry.coordinates;return g.reduce((a,b)=>Math.abs(b[1]-47.088)<Math.abs(a[1]-47.088)?b:a)});
await m.touchscreen.tap(...await at(m,ml));ok('telefoon: tik op de lijn',await waitN(m,3));const m1=await code(m);
const cdp=await m.context().newCDPSession(m),[mx,my]=await at(m,m1[1].slice(1).split(',').map(Number).reverse()),[nx,ny]=await at(m,[11.3205,47.0925]);
const T=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y}]});
await T('touchStart',mx,my);for(let i=1;i<=8;i++)await T('touchMove',mx+(nx-mx)*i/8,my+(ny-my)*i/8);await T('touchEnd');
await m.waitForTimeout(6000);const m2=await code(m);ok('telefoon: punt verslepen',m2.length===3&&m2[1]!==m1[1]&&m2[2]===m1[2],await sum(m));await shot(m,'7-telefoon-sleep');
await b.close();console.log(bad?bad+' fout':'alles goed');process.exit(bad?1:0)})();
