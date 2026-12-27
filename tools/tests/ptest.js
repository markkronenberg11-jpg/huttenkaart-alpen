const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:1200,height:800}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
for(const id of ['w161523244','n389786044','n2381632010']){
await pg.goto('https://markkronenberg11-jpg.github.io/huttenkaart-alpen/?v='+Date.now()+'#'+id);await pg.waitForTimeout(9000);
const btn=pg.locator('#pbtn');console.log(id,await btn.count()?await btn.textContent():'geen knop');
if(await btn.count()){await btn.click();await pg.waitForTimeout(500);console.log((await pg.locator('#pl').innerText()).slice(0,300).replace(/\n/g,' | '))}}
console.log('errs',errs);await b.close()})();
