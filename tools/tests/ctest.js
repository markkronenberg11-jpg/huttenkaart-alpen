const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage({viewport:{width:1200,height:800}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]||'http://localhost:8765/');await pg.waitForTimeout(8000);
await pg.locator('#tbtn').click();await pg.waitForTimeout(1500);
const n=await pg.locator('[data-cl]').count();console.log('classics',n);
for(const i of (process.argv[3]||"0,1,2,3,4,5,6,7").split(",").map(Number)){await pg.evaluate(i=>document.querySelector(`[data-cl="${i}"]`).click(),i);
 for(let k=0;k<60;k++){await pg.waitForTimeout(1000);const t=await pg.locator('#tstat').textContent().catch(()=>'');if(!/berekenen/.test(t||''))break}
 await pg.waitForTimeout(1500);
 const sum=await pg.locator('.tsum').innerText().catch(()=>'-');const msg=await pg.locator('.tmsg').innerText().catch(()=>'');
 console.log(i,sum.replace(/\n/g,' '),'|',msg.slice(0,140));}
// save test
await pg.evaluate(()=>document.querySelector("[data-cl=\"3\"]").click());await pg.waitForTimeout(15000);await pg.fill("#tname","Testtocht");await pg.click('#tsavebtn');await pg.waitForTimeout(800);
console.log('saved',await pg.locator('[data-sv]').count(), (await pg.locator('.tmsg').innerText().catch(()=>'')));
await pg.screenshot({path:'/tmp/w/ct.png'});
console.log('errs',errs);await b.close()})();
