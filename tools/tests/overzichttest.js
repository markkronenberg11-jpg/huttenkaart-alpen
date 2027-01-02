// Controle van het tabje Tochtoverzicht in de schets: de lijst, een tocht invullen, de kaart die meeloopt, delen en printen.
// node tools/tests/overzichttest.js [url van de schets] [map voor schermafbeeldingen] [computer|telefoon]
const {chromium}=require('playwright');
const U=process.argv[2]||'http://localhost:8765/schets/',OUT=process.argv[3],WIE=process.argv[4];
const iso=n=>{const d=new Date();d.setHours(12);d.setDate(d.getDate()+n);return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
const weer={daily:{time:[...Array(7)].map((_,k)=>iso(k)),weather_code:[0,2,51,63,75,95,45],temperature_2m_max:Array(7).fill(12),temperature_2m_min:Array(7).fill(3),precipitation_sum:Array(7).fill(1),snowfall_sum:Array(7).fill(0),precipitation_probability_max:Array(7).fill(40),wind_gusts_10m_max:Array(7).fill(40)},hourly:{freezing_level_height:Array(168).fill(3900)}};
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],...(process.env.HTTPS_PROXY&&!/localhost/.test(U)?{proxy:{server:process.env.HTTPS_PROXY}}:{})});let fout=0;
 const ok=(n,v,x='')=>{console.log(v?'goed':'FOUT',n,v?'':JSON.stringify(x));if(!v)fout++};
 for(const [wie,opt] of [['computer',{viewport:{width:+process.env.BREED||1280,height:860}}],['telefoon',{viewport:{width:375,height:760},hasTouch:true,isMobile:true,colorScheme:'dark'}]].filter(x=>!WIE||x[0]===WIE)){
  const c=await b.newContext({...opt,reducedMotion:'reduce',deviceScaleFactor:OUT?2:1}),p=await c.newPage();p.setDefaultTimeout(15000);const o=(n,v,x)=>ok(wie+': '+n,v,x);p.on('pageerror',e=>o('geen paginafout',false,e.message));
  await p.route('https://api.open-meteo.com/**',r=>r.fulfill({json:weer,headers:{'access-control-allow-origin':'*'}}));
  const foto=(n,a={})=>OUT?p.screenshot({path:`${OUT}/overzicht-${wie}-${n}.png`,...a}):0,ev=(f,a)=>p.evaluate(f,a),past=async n=>o('past in de breedte: '+n,await ev(()=>document.documentElement.scrollWidth<=Math.min(innerWidth,screen.width)),await ev(()=>[...document.querySelectorAll('#o *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,5).map(e=>e.className||e.tagName)));
  await p.goto(U+'#tocht');await p.waitForSelector('.tkw',{timeout:60000});o('lege lijst legt uit wat je kunt doen',/nog geen tochten/.test(await p.innerText('#o')));await past('lege lijst');await foto('leeg');
  await p.click('#o [data-o=rondje-ratikon]');await p.waitForSelector('#oi .dgb');o('adres per tocht',await ev(()=>location.hash)==='#tocht/rondje-ratikon');
  o('eerste dag open, de rest dicht',await p.locator('.dgk[aria-expanded=true]').count()===1);await past('tocht');o('dagen staan onder elkaar, over de hele breedte',await ev(()=>{const d=[...document.querySelectorAll('.dgb')].map(e=>e.getBoundingClientRect()),l=document.querySelector('#oi').clientWidth;return d.every((r,i)=>r.width>l-4&&(!i||r.top>=d[i-1].bottom-1))}));
  await p.waitForTimeout(OUT?5000:800);await foto('tocht');
  // invullen
  await p.click('[data-pers="1"]');o('aantal mensen',await p.innerText('#rp')==='3'&&/3 personen/.test(await p.innerText('#s-kost')));
  o('alleen het aantal mensen slaat de tocht niet op',await p.locator('[data-tx=pin]').count()===1);
  await p.fill('#rd','2027-07-10');await p.waitForSelector('[data-tx=los]');
  const d2=await p.innerText('.dgb:nth-child(2) small');o('dag 2 is zondag 11 juli',/Dag 2 · zondag 11 juli/.test(d2),d2);
  await p.fill('#rd','2027-10-25');o('waarschuwing bij dichte hutten in oktober en november',/Dicht in (oktober|november)/.test(await p.innerText('#oi .wl')),await p.innerText('#oi'));await p.fill('#rd','2027-07-10');
  // reserveren: het vinkje bij de dag en in de lijst zijn hetzelfde
  const vg=()=>p.innerText('#og .vg'),v0=await vg();await p.locator('.dgb [data-vk^="h:"]').first().check();
  o('vinkje bij de dag telt mee',v0!==await vg(),[v0,await vg()]);o('en staat in de lijst',await p.locator('#s-regel [data-vk^="h:"]').first().isChecked());o('gereserveerd staat in de kop',await p.locator('.dgb').filter({hasText:'✓ gereserveerd'}).count()===1);
  await p.fill('#rgt','Hond <b>uitbesteden</b>');await p.press('#rgt','Enter');o('eigen regel, veilig',/Hond <b>uitbesteden<\/b>/.test(await p.innerText('#s-regel')));
  await p.click('[data-pak]');await p.locator('#s-regel [data-vk^="p:"]').first().check();o('paklijst telt',/1 van 13 ingepakt/.test(await p.innerText('#s-regel')));
  const ko=()=>p.innerText('#s-kost');o('geen eten en drinken in de kosten',!/Eten en drinken/.test(await ko())&&!await p.locator('#qe').count());await p.fill('#kot','Benzine');await p.fill('#kob','90,00');await p.press('#kob','Enter');o('eigen kosten tellen mee',/Benzine[\s\S]*€ 90\s+€ 30/.test(await ko())&&/Samen ongeveer/.test(await ko()),await ko());
  const k0=await ko();await p.check('#og #ql');o('lid bovenaan verandert de prijs',k0!==await ko()&&/voor leden/.test(await ko()));await p.uncheck('#og #ql');
  const kl=()=>ev(()=>new Set([...document.querySelectorAll('#opf svg path[fill]')].map(e=>e.getAttribute('fill'))).size);const k1=await kl();await foto('profiel-moeilijkheid');await p.locator('#opf [value=h]').check();o('rustig profiel: één kleur, hutten erin',await kl()<k1&&await p.locator('#opf svg g').count()>=5,[k1,await kl()]);await ev(()=>document.querySelector('#og').scrollIntoView());await foto('profiel-rustig');
  await past('ingevuld');if(OUT){await p.locator('#s-regel').scrollIntoViewIfNeeded();await ev(()=>document.querySelector('#s-regel').scrollIntoView());await foto('regelen')}
  // de kaart loopt mee
  await p.mouse.move(2,2);await ev(()=>document.querySelector('.dgb:nth-child(3)').scrollIntoView());await p.waitForTimeout(300);
  const M=await ev(()=>{const r=document.querySelector('#m3').getBoundingClientRect();return {t:r.top,b:r.bottom,nu:document.querySelector('.dgb.nu')?.dataset.dag,h:innerHeight}});o('kaart blijft in beeld en een dag licht op',M.t>=-1&&M.b<=M.h+1&&!!M.nu,M);await p.waitForTimeout(OUT?2500:0);await foto('meelopen');
  const r=await ev(()=>{const m=__schets.maps.m3,t=__schets.D.tours.find(t=>t.id==='rondje-ratikon'),h=__schets.D.huts[t.L[2].b];m.vv=m.v;const q=m.map.project([h.lo,h.la]),R=document.querySelector('#m3').getBoundingClientRect();return {x:R.left+q.x,y:R.top+q.y,n:3}});
  await p.mouse.click(r.x,r.y);await p.waitForTimeout(300);o('klik op een hut op de kaart opent die dag',await p.locator(`.dgk[data-dk="${r.n}"]`).getAttribute('aria-expanded')==='true',r);
  // weer vlak voor vertrek
  await p.fill('#rd',iso(1));await p.waitForSelector('#oi .weer .wd');o('weer van de goede dag',(await p.locator('#oi .weer [aria-pressed=true]').first().getAttribute('aria-label')).includes(' '+new Date(iso(1)+'T12:00').getDate()+' '));if(OUT){await ev(()=>document.querySelector('.slp').scrollIntoView());await p.waitForTimeout(800);await foto('hut')}await p.fill('#rd','2027-07-10');
  // herladen, lijst, delen
  await p.reload();await p.waitForSelector('#oi .dgb');o('alles blijft bewaard',await p.inputValue('#rd')==='2027-07-10'&&/Hond/.test(await p.innerText('#s-regel')));
  const u=await ev(async()=>{let u='';Object.defineProperty(navigator,'share',{value:async o=>{u=o.url},configurable:true});Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{u=s}},configurable:true});document.querySelector('[data-tx=deel]').click();await new Promise(r=>setTimeout(r,100));return u});o('link met datum en personen',/#voorbeeld=rondje-ratikon&s=2027-07-10&p=3$/.test(u),u);
  await p.goto(U+'#tocht');await p.waitForSelector('.tkr');const k=await p.innerText('.tkr');o('kaartje in de lijst',/Rondje Rätikon/.test(k)&&/juli 2027/.test(k)&&/geregeld/.test(k),k);
  // kaartje met de route over het plaatje, en een echte bergfoto bovenaan
  if(wie==='computer')await p.hover('.tkr');else await p.tap('.tkm');await p.waitForSelector('.tkx .mkd.aan');o('kaartje met de route over het plaatje',await ev(()=>{const c=document.querySelector('.mkd .ov');return c.getContext('2d').getImageData(0,0,c.width,c.height).data.some((v,i)=>i%4===3&&v)}));await p.waitForTimeout(OUT?4000:0);await foto('routekaartje');
  if(wie==='computer')await p.mouse.move(2,2);else await p.tap('.tkm');await p.waitForSelector('.tkx .mkd:not(.aan)',{state:'attached'});o('en weer weg',!await p.locator('.mkd.aan').count());
  o('bergfoto bovenaan, met maker',await ev(async()=>{const h=document.querySelector('.th0'),u=getComputedStyle(h).backgroundImage.match(/url\("(.*bergen.*)"\)/)?.[1];return !!u&&(await fetch(u)).ok&&/·/.test(getComputedStyle(h.querySelector('.fcr span+span'),'::before').content)}));
  const c2=await b.newContext(opt),q=await c2.newPage();await q.goto(u);await q.waitForSelector('#oi .dgb',{timeout:60000});o('gedeelde link geeft datum en personen',await q.inputValue('#rd')==='2027-07-10'&&await q.innerText('#rp')==='3');await c2.close();
  // aanpassen maakt een eigen tocht, met wat je al invulde
  await p.click('.tkr');await p.waitForSelector('[data-tx=bewaar]');await p.click('[data-tx=bewaar]');await p.waitForFunction(()=>__schets.S.actief,null,{timeout:60000});await p.waitForTimeout(300);
  await ev(()=>document.getElementById('psav').click());const e=await ev(()=>{const s=__schets.S;return {t:s.tochten.length,r:s.reis}});o('aangepaste tocht houdt datum en vinkjes',e.t===1&&Object.keys(e.r).filter(k=>k.startsWith('eigen-')&&e.r[k].d==='2027-07-10').length===1&&!e.r['rondje-ratikon'],e);
  await ev(()=>{const t=__schets.S.tochten[0],l=Object.keys(t.plan);t.x={0:[['r']]};t.park=[47.1,9.8];location.hash='tocht'});await p.waitForSelector('.tkr');o('één kaartje na aanpassen',await p.locator('.tkr').count()===1);await p.waitForTimeout(300);await foto('lijst');await p.click('.tkr');await p.waitForSelector('#oi .dgb');
  await p.click('[data-dk=open]');o('rustdag als eigen dag',/Rustdag/.test(await p.innerText('.dgl'))&&/2 nachten/.test(await p.innerText('#s-regel')));await past('eigen tocht, alles open');if(OUT&&wie==='computer')await foto('eigen',{fullPage:true});
  // printen
  await p.emulateMedia({media:'print'});await ev(()=>dispatchEvent(new Event('beforeprint')));const pr=await p.innerText('body');o('print: dagen, telefoon en lijst',/Dag 1/.test(pr)&&/\+4\d/.test(pr)&&/Nog te regelen/.test(pr)&&!/Kaart verbergen/.test(pr),pr.slice(0,300));await foto('print',{fullPage:true});await ev(()=>dispatchEvent(new Event('afterprint')));await c.close()}
 await b.close();console.log(fout?fout+' fout':'alles goed');process.exit(fout?1:0)})().catch(e=>{console.error(e.message);process.exit(1)});
