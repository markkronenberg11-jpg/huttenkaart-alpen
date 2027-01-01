// Zoekt tochten die aan je eisen voldoen en geeft ze een score (issue #70). Werkt in de browser en in Node.
//   const Z=Tochtzoeker(TOCHTDATA); Z.zoek({dagen:5,rond:true,bus:45,min:3,max:7,T:3,gl:false,vf:false,start:''})
(function(w){
const mx=111320*Math.cos(47.05*Math.PI/180),my=110540;
function Tochtzoeker(D){
 const P={};for(const h of [...D.haltes,...D.hutten])P[h.i]=h;
 D.routes.forEach((r,i)=>{r.id=i;let a=0,b=0;r.L=[];for(let k=0;k<r.g.length;k+=2){a+=r.g[k];b+=r.g[k+1];r.L.push([a/1e5,b/1e5])}});
 const afst=(a,b)=>Math.hypot((a.la-b.la)*my,(a.lo-b.lo)*mx);
 // vakjes van 50 m langs de lijn, om te zien of twee dagen over hetzelfde pad gaan
 const V=new Map();
 function vak(r){let s=V.get(r.id);if(s)return s;s=[];for(let i=1;i<r.L.length;i++){const a=r.L[i-1],b=r.L[i],n=Math.max(1,Math.ceil(Math.hypot((a[0]-b[0])*my,(a[1]-b[1])*mx)/25));for(let k=0;k<n;k++){const y=(a[0]+(b[0]-a[0])*k/n)*my,x=(a[1]+(b[1]-a[1])*k/n)*mx;s.push(Math.round(x/50)*1e6+Math.round(y/50))}}
  const ring=new Set();for(const c of s)for(const d of [0,1,-1,1e6,-1e6])ring.add(c+d);s={p:s,ring};V.set(r.id,s);return s}
 // km van r die ook in q zit
 const DU=new Map(),dub1=(r,q)=>{const k=r.id*1e4+q.id;let v=DU.get(k);if(v===undefined){if(r===q)v=r.km;else{const a=vak(r),b=vak(q);let n=0;for(const c of a.p)if(b.ring.has(c))n++;v=n/(a.p.length||1)*r.km}DU.set(k,v)}return v};
 const dubbel=(A,B)=>{let t=0;for(const x of A.st)for(const y of B.st)t+=dub1(x.r,y.r);return t};
 const keer=(r,a)=>r.a===a?{r,n:r.b,t:r.t,up:r.up,dn:r.dn,om:0}:{r,n:r.a,t:r.u,up:r.dn,dn:r.up,om:1};
 const sam=st=>{const o={st,t:0,km:0,up:0,dn:0,T:0,gl:0,vf:0,onb:0,weg:0};for(const s of st){o.t+=s.t;o.km+=s.r.km;o.up+=s.up;o.dn+=s.dn;o.T=Math.max(o.T,s.r.T);o.gl|=s.r.gl;o.vf|=s.r.vf;o.onb+=s.r.km*s.r.unk;o.weg+=s.r.km*(s.r.weg||0)}
  let h=0,n=0;for(const s of st)for(const e of s.r.e){n++;if(e>1900)h++}o.hoog=n?h/n:0;o.b=st[st.length-1].n;return o};
 const bustijd=(a,b)=>a===b?0:P[a].bus===null||P[b].bus===null?Infinity:Math.round((5+Math.abs(P[a].bus-P[b].bus)*2)/5)*5;
 const standaard={dagen:5,rond:false,bus:45,min:3,max:7,T:3,gl:false,vf:false,start:''};
 function zoek(eis){
  const E={...standaard,...eis},mag=r=>r.T<=E.T&&(E.gl||!r.gl)&&(E.vf||!r.vf);
  const B={},bij=(a,s)=>(B[a]=B[a]||[]).push(s),uit={},heen={};
  for(const r of D.routes){if(!mag(r))continue;if(r.a[0]==='h'){const s=keer(r,r.a),z=keer(r,r.b);if(!P[r.b].s)continue;
    // de eerste en laatste dag mogen korter, want je moet ook nog reizen
    if(s.t<=E.max&&s.t>=Math.min(E.min,1.5))(heen[r.a]=heen[r.a]||[]).push(sam([s]));if(z.t<=E.max&&z.t>=Math.min(E.min,1.5))(uit[r.b]=uit[r.b]||[]).push(sam([z]))}
   else{bij(r.a,keer(r,r.a));bij(r.b,keer(r,r.b))}}
  // dagen van hut naar hut: de snelste weg, hooguit langs twee andere hutten
  const dag={};
  for(const h of D.hutten){if(!h.s)continue;const best={};const loop=(a,t,st)=>{for(const s of B[a]||[]){const n=s.n,tt=t+s.t;if(tt>E.max||n===h.i||st.some(x=>x.n===n)||best[n]&&best[n].t<=tt)continue;
     // niet over hetzelfde stuk terug
     if(st.some(x=>dub1(s.r,x.r)>.6))continue;const q=[...st,s];best[n]={t:tt,st:q};if(q.length<3)loop(n,tt,q)}};loop(h.i,0,[]);
   dag[h.i]=Object.entries(best).filter(([n,b])=>P[n].s&&b.t>=E.min&&afst(P[n],h)>500).map(([,b])=>sam(b.st))}
  const gevonden=new Map(),N=E.dagen;let stappen=0;
  const starts=Object.keys(heen).filter(s=>!E.start||s===E.start),max=250000/Math.max(1,starts.length);
  const hus=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
  const past=(d,ds)=>ds.every(x=>dubbel(d,x)<Math.max(1,.25*Math.min(d.km,x.km)));
  for(const s of starts){let b=0;const ga=(ds,ben)=>{if(b++>max)return;const hier=ds[ds.length-1].b;
    if(ds.length===N-1){for(const d of uit[hier]||[]){const bt=bustijd(s,d.b);if(E.rond?d.b!==s:bt>E.bus)continue;if(!past(d,ds))continue;const t=maak(s,[...ds,d],bt),k=ben.join();const o=gevonden.get(k);if(!o||t.score>o.score)gevonden.set(k,t)}return}
    for(const d of hus(dag[hier]||[])){if(ben.includes(d.b)||!past(d,ds))continue;ga([...ds,d],[...ben,d.b])}};
   for(const d of hus(heen[s]))ga([d],[d.b]);stappen+=b}
  const alle=[...gevonden.values()].sort((a,b)=>b.score-a.score);
  return {alle,stappen}}
 // score van 0 tot 100 met de redenen erbij
 function maak(s,d,bus){
  const e=d[d.length-1].b,som=k=>d.reduce((a,x)=>a+x[k],0),km=som('km'),t=som('t'),g=t/d.length;
  let dub=0;for(let i=0;i<d.length;i++)for(let j=0;j<i;j++)dub+=dubbel(d[i],d[j]);
  // ruimte binnen de lijn: 1 = cirkel, 0 = heen en weer of zigzag
  const pt=[];for(const x of d)for(const q of x.st){const L=q.om?[...q.r.L].reverse():q.r.L;for(let i=0;i<L.length;i+=3)pt.push([L[i][1]*mx,L[i][0]*my])}
  let op=0,om=0;for(let i=0;i<pt.length;i++){const a=pt[i],b=pt[(i+1)%pt.length];op+=(a[0]-pt[0][0])*(b[1]-pt[0][1])-(b[0]-pt[0][0])*(a[1]-pt[0][1]);om+=Math.hypot(a[0]-b[0],a[1]-b[1])}
  const ruim=Math.min(1,Math.abs(op)/2*4*Math.PI/(om*om)/.45);
  let ver=0;for(const p of pt)ver=Math.max(ver,Math.hypot(p[0]-pt[0][0],p[1]-pt[0][1]));
  const open=s===e?0:afst(P[s],P[e])/ver,vorm=s===e?'rond':open<.6?'hoef':'lijn';
  const sp=Math.sqrt(d.reduce((a,x)=>a+(x.t-g)**2,0)/d.length),eerste=Math.max(0,d[0].t-g);
  const hoog=d.reduce((a,x)=>a+x.hoog*x.km,0)/km;
  const pnt={vorm:(s===e?18:vorm==='hoef'?15:8)+12*ruim,bus:-bus*.1,dubbel:-90*dub/km,balans:20-7*sp,eerste:-4*eerste,hoog:45*hoog,weg:-25*som('weg')/km-10*som('onb')/km,vraag:-3*d.slice(0,-1).filter(x=>/aanvraag/.test(P[x.b].t)).length};
  const score=Math.max(0,Math.min(100,10+Object.values(pnt).reduce((a,b)=>a+b,0)));
  return {s,e,d,bus,km,t,up:som('up'),dn:som('dn'),T:Math.max(...d.map(x=>x.T)),gl:d.some(x=>x.gl),vf:d.some(x=>x.vf),dub,ruim,vorm,score,pnt,hutten:d.slice(0,-1).map(x=>x.b)}}
 // willekeurig uit de beste: hoe hoger de score, hoe meer kans; niet wat je net al zag
 function kies(alle,gezien=[]){if(!alle.length)return null;let p=alle.filter((t,i)=>i<40&&t.score>=alle[0].score-15);const n=p.filter(t=>!gezien.includes(t.hutten.join()));if(n.length)p=n;
  const g=p.map(t=>Math.exp((t.score-alle[0].score)/8));let r=Math.random()*g.reduce((a,b)=>a+b,0);for(let i=0;i<p.length;i++)if((r-=g[i])<=0)return p[i];return p[0]}
 return {P,zoek,kies,standaard,bustijd}}
if(typeof module!=='undefined')module.exports=Tochtzoeker;else w.Tochtzoeker=Tochtzoeker;
})(typeof window!=='undefined'?window:globalThis);
