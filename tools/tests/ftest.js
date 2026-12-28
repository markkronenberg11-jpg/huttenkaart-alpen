// Controleer of foto's laden: node tools/tests/ftest.js <url> <schermafdrukmap> <id> [id ...]
const {chromium}=require('playwright');
(async()=>{const [url,map,...ids]=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const errs=[];
for(const id of ids){const pg=await b.newPage({viewport:{width:1200,height:800}});pg.on('pageerror',e=>errs.push(id+' '+e.message));
await pg.goto(url+'#'+id,{waitUntil:'domcontentloaded'});await pg.waitForSelector('#hut h2, #peak h2',{timeout:60000,state:'visible'});await pg.waitForTimeout(3000);
console.log(id,await pg.evaluate(()=>{const p=document.querySelector(document.querySelector('#hut').hidden?'#peak':'#hut'),i=p.querySelector('img');return [p.querySelector('h2').textContent,i?i.naturalWidth+'x'+i.naturalHeight:'geen foto',(p.querySelector('.credit')||{}).textContent,(p.querySelector('.credit a')||{}).href].join(' | ')}));
await pg.screenshot({path:map+'/'+id+'.png'});await pg.close()}
console.log('fouten',errs);await b.close()})();
