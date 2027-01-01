// Controle van de tochtzoeker: node tools/tochtplanner/test.js
const fs=require('fs'),path=require('path'),M=path.join(__dirname,'../../proef/willekeurige-tocht/');
global.window={};eval(fs.readFileSync(M+'data.js','utf8'));const Z=require(M+'zoek.js')(window.TOCHTDATA),n=i=>Z.P[i].n;
let fout=0;const moet=(ok,t)=>{if(!ok){fout++;console.log('FOUT:',t)}};
const toon=t=>console.log(' ',t.score.toFixed(0).padStart(3),t.vorm,'bus',t.bus,'|',n(t.s),'>',t.hutten.map(n).join(' > '),'>',n(t.e),'|',t.d.map(x=>x.t.toFixed(1)+'u T'+x.T).join(', '),'| dubbel',t.dub.toFixed(1),'km');
for(const [naam,e] of [['5 dagen, terug bij start',{rond:true}],['5 dagen, maakt niet uit',{}],['5 dagen T4',{T:4}],['3 dagen rond',{dagen:3,rond:true}],['3 dagen T2',{dagen:3,T:2}],['7 dagen T4',{dagen:7,T:4}],['9 dagen T4',{dagen:9,T:4,min:2.5}],['5 dagen start Neustift rond T4',{start:'h3',rond:true,T:4}]]){
 const t0=Date.now(),r=Z.zoek(e),E={...Z.standaard,...e};console.log(`${naam}: ${r.alle.length} tochten, ${Date.now()-t0} ms, ${r.stappen} stappen`);r.alle.slice(0,6).forEach(toon);
 for(const t of r.alle){moet(t.d.length===E.dagen,'dagen');moet(t.T<=E.T&&!t.gl&&!t.vf,'moeilijkheid');moet(t.d.every(x=>x.t<=E.max),'te lang');moet(t.d.slice(1,-1).every(x=>x.t>=E.min),'te kort');moet(!E.rond||t.s===t.e,'niet rond');moet(t.bus<=E.bus,'bus');moet(new Set(t.hutten).size===t.hutten.length,'hut dubbel');
  let h=t.s;for(const x of t.d)for(const q of x.st){moet((q.om?q.r.b:q.r.a)===h,'sluit niet aan');h=q.n}moet(h===t.e,'einde');moet(!E.start||t.s===E.start,'start')}}
// de Stubaier Höhenweg moet gevonden worden en hoog scoren
const SHW='w84674198 w84547654 w168890140 w103209591 w117966153 w172609525 w477497580 w27028455'.split(' '),r=Z.zoek({dagen:9,T:4,min:2.5,bus:60});
const i=r.alle.findIndex(t=>t.hutten.join()===SHW.join()||t.hutten.join()===[...SHW].reverse().join());
console.log('Stubaier Höhenweg: plek',i+1,'van',r.alle.length);if(i>=0)toon(r.alle[i]);moet(i>=0&&i<r.alle.length*.1,'Stubaier Höhenweg niet bij de beste 10%');
console.log(fout?fout+' fouten':'alles goed');process.exit(fout?1:0);
