// Zoekt vooraf in elk vak of er bij elk niveau tochten zijn, zodat de pagina daar het eerst kijkt. Na inpakken.js: node tools/tochtplanner/rang.js
// Schrijft g in d/index.json: per vak de beste score bij T2 tot en met T6 voor 3 dagen en daarna voor 5 dagen (0 = niets gevonden).
const {Worker,isMainThread,parentPort,workerData}=require('worker_threads'),fs=require('fs'),path=require('path'),M=path.join(__dirname,'../../proef/willekeurige-tocht/'),T=require(M+'zoek.js');
const IX=JSON.parse(fs.readFileSync(M+'d/index.json')),per={};for(const s of IX.s)(per[s[5]]=per[s[5]]||[]).push(s[6]);
if(isMainThread){const n=Math.max(1,require('os').cpus().length-1),K=Object.keys(per),g={};
 Promise.all([...Array(n)].map((_,i)=>new Promise((ok,nee)=>new Worker(__filename,{workerData:K.filter((_,j)=>j%n===i)}).on('message',o=>Object.assign(g,o)).on('error',nee).on('exit',ok)))).then(()=>{
  IX.g=g;fs.writeFileSync(M+'d/index.json',JSON.stringify(IX));console.log('vakken met een tocht (3 dagen T2-T6, 5 dagen T2-T6):',[...Array(10)].map((_,i)=>Object.values(g).filter(x=>x[i]).length).join(' '))})}
else{const o={};for(const k of workerData){const z=T(T.rondom(k).filter(q=>q in IX.v).map(q=>JSON.parse(fs.readFileSync(M+`d/${q}.json`))));
 o[k]=[3,5].flatMap(dagen=>[2,3,4,5,6].map(t=>Math.round(z.zoek({...T.standaard,dagen,...T.niveau(t)},per[k],t>4?600:250).alle.reduce((m,x)=>Math.max(m,x.score),0))))}parentPort.postMessage(o)}
