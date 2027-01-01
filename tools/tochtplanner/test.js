// Controle van de tochtzoeker over de hele Alpen: node tools/tochtplanner/test.js
const fs=require('fs'),path=require('path'),M=path.join(__dirname,'../../proef/willekeurige-tocht/'),T=require(M+'zoek.js'),J=f=>JSON.parse(fs.readFileSync(f));
const IX=J(M+'d/index.json'),laad=k=>fs.existsSync(M+`d/${k}.json`)?J(M+`d/${k}.json`):null,zoeker=k=>T(T.rondom(k).map(laad).filter(Boolean));
let fout=0;const moet=(ok,t)=>{if(!ok){if(fout++<15)console.log('FOUT:',t)}};
const toon=(t,P)=>console.log('   ',t.score.toFixed(0).padStart(3),t.vorm,'bus',t.bus,'|',P[t.s].n,'>',t.hutten.map(h=>P[h].n).join(' > '),'>',P[t.e].n,'|',t.d.map(x=>x.t.toFixed(1)+'u T'+x.T).join(', '));
const klopt=(t,E,P)=>{moet(t.d.length===E.dagen,'dagen');moet(t.T<=E.T,'moeilijkheid');moet((E.gl||!t.gl)&&(E.vf||!t.vf),'gletsjer of klettersteig');moet(t.d.every(x=>x.t<=E.max),'te lang');moet(t.d.slice(1,-1).every(x=>x.t>=E.min),'te kort');moet(E.rond?t.s===t.e:t.bus<=E.bus,'einde of bus');moet(new Set(t.hutten).size===t.hutten.length,'hut dubbel');moet(t.hutten.every(h=>P[h].s),'geen slaaphut');
 let h=t.s;for(const x of t.d)for(const q of x.st){moet((q.om?q.r.b:q.r.a)===h,'sluit niet aan');h=q.n}moet(h===t.e,'klopt niet aan het eind')};
// 1. in elk vak dezelfde vraag stellen, en per land tellen waar iets uitkomt
const per={},land={};for(const s of IX.s){(per[s[5]]=per[s[5]]||[]).push(s[6]);land[s[5]]=s[4]}
const vr=[['5 dagen, maakt niet uit',{}],['3 dagen rond',{dagen:3,rond:true}],['7 dagen T4',{dagen:7,T:4}]],tel=vr.map(()=>({}));let lang=0;
for(const k in per){const Z=zoeker(k);vr.forEach(([n,e],i)=>{const E={...T.standaard,...e},t0=Date.now(),r=Z.zoek(E,per[k],200);lang=Math.max(lang,Date.now()-t0);r.alle.forEach(t=>klopt(t,E,Z.P));const q=tel[i][land[k]]=tel[i][land[k]]||{vakken:0,raak:0,goed:0};q.vakken++;if(r.alle.length)q.raak++;if(r.alle.length&&r.alle[0].score>=60)q.goed++})}
vr.forEach(([n],i)=>console.log(n+':',Object.entries(tel[i]).map(([l,q])=>`${l} ${q.raak}/${q.vakken} vakken met een tocht, ${q.goed} met score 60+`).join('; ')));console.log('langste zoektijd bij een grens van 200 ms:',lang,'ms');
// 2. bekende tochten: zijn ze te maken, en welke plek krijgen ze tussen willekeurige tochten van dezelfde lengte?
for(const c of J(path.join(__dirname,'../../classics.json'))){const h=c.t.split('|').map(x=>x.replace(/^~/,'')),H=J(path.join(__dirname,'../../huts.json')),a=H.find(x=>x.i===h[h.length>>1]),k=Math.floor(a.lo/.5)+'_'+Math.floor(a.la/.35);
 const alle=()=>{const [x,y]=k.split('_').map(Number),o=[];for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)o.push((x+i)+'_'+(y+j));return o.map(laad).filter(Boolean)};
 const E={dagen:h.length+1,T:6,min:.5,max:11,bus:60,gl:true,vf:true},V=alle();for(const v of V)for(const q of v.h)if(!h.includes(q.i))q.s=0;const Z=T(V),st=V.flatMap(v=>v.s.map(s=>s.i));
 const mist=h.filter(i=>!Z.P[i]||!Z.P[i].s).map(i=>(H.find(x=>x.i===i)||{}).n);let r=Z.zoek(E,st,1500).alle;const g=r.length;if(!r.length){ // zonder eis aan de bus
  for(const v of V)for(const s of v.s)for(const q of V)for(const z of q.s)if(s!==z)s.b[z.i]=s.b[z.i]||[60,0];r=T(V).zoek(E,st,1500).alle}
 console.log(c.n+':',mist.length?'ontbreekt: '+mist.join(', '):r.length?(g?'gevonden':'gevonden, maar zonder korte bus terug'):'NIET gevonden');if(r.length)toon(r[0],Z.P)}
// 3. de Stubaier Höhenweg moet tussen de beste 10% van de tochten van 9 dagen in dat gebied staan
{const SHW='w84674198 w84547654 w168890140 w103209591 w117966153 w172609525 w477497580 w27028455'.split(' '),Z=zoeker('22_134'),r=Z.zoek({dagen:9,T:4,min:2.5,max:7,bus:60},per['22_134'],12000),i=r.alle.findIndex(t=>[SHW.join(),[...SHW].reverse().join()].includes(t.hutten.join()));console.log('Stubaier Höhenweg: plek',i+1,'van',r.alle.length,r.klaar?'(alles bekeken)':'(niet alles bekeken)');moet(i>=0&&i<r.alle.length*.1,'Stubaier Höhenweg')}
console.log(fout?fout+' fouten':'alles goed');process.exit(fout?1:0);
