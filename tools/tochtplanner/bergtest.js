// Controle van Combinatie en Bergbeklimmen: node tools/tochtplanner/bergtest.js [v = voorbeelden tonen]
const fs=require('fs'),path=require('path'),M=path.join(__dirname,'../../proef/willekeurige-tocht/'),T=require(M+'zoek.js'),J=f=>JSON.parse(fs.readFileSync(f)),IX=J(M+'d/index.json'),per={};
const buurt=new Set(IX.k.flatMap(k=>T.rondom(k)));for(const s of IX.s)if(buurt.has(s[5]))(per[s[5]]=per[s[5]]||[]).push(s[6]);
let fout=0;const moet=(ok,t)=>{if(!ok&&fout++<15)console.log('FOUT:',t)},GR='FPA',Z={};for(const k in per)Z[k]=T(T.rondom(k).filter(q=>q in IX.v).map(q=>J(M+`d/${q}.json`)));
const V=[];for(const graad of GR)for(const dagen of [3,4,5,6])V.push({soort:'berg',graad,dagen});for(const graad of GR)for(const t of [3,4,6])for(const [dagen,toppen] of [[4,1],[5,2],[6,2]])V.push({soort:'combi',graad,...T.niveau(t),gl:t>4,dagen,toppen});
for(const e of V){const E={...T.standaard,...e},A=new Map();let P;for(const k in per){const r=Z[k].zoek(E,per[k],120).alle;for(const t of r){A.set(T.naam(t),[t,Z[k].P]);P=Z[k].P;
  const n=t.d.filter(d=>d.top),K=E.soort==='berg'?E.dagen-2:E.toppen;moet(t.d.length===E.dagen,'dagen');moet(n.length===K,'aantal toppen');moet(new Set(n.map(d=>d.top.n)).size===K,'top dubbel');moet(n.every(d=>GR.indexOf(d.top.g[0])<=GR.indexOf(E.graad)),'graad te hoog');moet(n.filter(d=>d.top.g[0]===E.graad).length>=K/2,'graad te laag');
  let h=t.s;for(const d of t.d)for(const q of d.st){moet((q.om?q.r.b:q.r.a)===h,'sluit niet aan');h=q.n}moet(h===t.e,'eind');if(E.soort==='berg')moet(new Set(t.hutten).size===1&&t.s===t.e,'vaste hut');else moet(t.d.filter(d=>!d.top).every(d=>d.T<=E.T&&(E.gl||!d.gl)),'looproute te zwaar')}}
 const l=[...A.values()].sort((a,b)=>b[0].score-a[0].score);console.log(E.soort,E.soort==='combi'?'T'+E.T:'',E.graad,E.dagen+'d',E.soort==='combi'?E.toppen+' toppen':'',l.length,'tochten, beste',l.length?l[0][0].score|0:'-');
  moet(l.length||E.dagen>5,'niets gevonden');moet(l.every(([t])=>t.toppen.every(x=>x.e>=(E.soort==='berg'?3000:2800))),'top te laag');
 if(process.argv[2])for(const [t,P] of l.slice(0,2))console.log('   ',P[t.s].n,'>',t.d.map((d,i)=>(d.top?`[${d.top.n} ${d.top.e} ${d.top.g}] `:'')+P[d.b].n+` ${d.t.toFixed(0)}u T${d.T}`).join(' > '),'dal',t.dal.toFixed(1))}
console.log(fout?fout+' fouten':'alles goed');process.exit(fout?1:0);
