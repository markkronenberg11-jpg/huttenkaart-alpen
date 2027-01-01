// Zoekt tochten die aan je eisen voldoen en geeft ze een score (issue #70). Werkt in de browser en in Node.
//   const Z=Tochtzoeker([vak, vak, ...]);           vakken uit d/<x>_<y>.json (gemaakt door tools/tochtplanner/inpakken.js)
// soort: 'hut' = huttentocht; 'combi' = van hut naar hut met een aantal toppen onderweg (toppen, graad F, P of A);
//        'berg' = naar één hut, elke dag een top, en weer naar beneden. Topdagen staan in k van een vak (camptocamp.py).
//   Z.zoek({dagen:5,rond:true,bus:45,min:3,max:7,T:3,gl:false,vf:false},[id's van beginpunten])
(function(w){
const my=110540,som=a=>{let v=0;return a.map(x=>v+=x)};
const standaard={dagen:5,rond:false,bus:45,min:3,max:6,T:3,gl:false,vf:false,biv:false,soort:'hut',graad:'P',toppen:2};
const GR='FPA',gr=d=>GR.indexOf(d.top.g[0]);
// Echt in de bergen, bij elke moeilijkheid: v = km door een dorp, d = km door dorp, lage weide of dalbodem samen.
// dag = grens per dag tussen twee hutten, dal = grens op de eerste en laatste dag (weg = km asfalt), tocht = km dal plus asfalt in de hele tocht
// (bij lange tochten perdag per dag), laag = km onder 1500 m in de hele tocht. Bij T5 is alles strenger.
const BERG={hut:1300,gem:1550,dag:{v:.5,d:1.2},dal:{v:1.5,d:3,weg:2},tocht:4,perdag:.7,laag:10};
// RUIM: zonder strenge grens voor het dal, alleen voor de controle met bekende tochten (die beginnen vaak midden in een dorp)
const RUIM={dag:{v:.5,d:2},dal:{v:2,d:6,weg:3},tocht:14,perdag:1,laag:99};
const BERG5={hut:1500,gem:1900,dag:{v:1,d:2.2},dal:{v:1.9,d:3.2,weg:2},tocht:3.5,perdag:.6,laag:5};
// De gekozen T is het niveau van de hele tocht: techniek, uren, hoogtemeters en hoogte samen.
// Zwaarte van een dag = uren + hoogtemeters/300 + (hoogste punt-2000)/500 + (T-2). z = grenzen voor het gemiddelde per dag, doel = ideaal,
// top = zo hoog komt de tocht minstens, dagtop = gemiddeld hoogste punt per dag, uren = voorstel voor het aantal uren lopen per dag.
const NIV={2:{z:[0,7],doel:5.8,top:0,dagtop:0,uren:[2,5]},3:{z:[6.6,8.6],doel:7.6,top:2000,dagtop:0,uren:[3,6]},4:{z:[8.3,10.4],doel:9.4,top:2400,dagtop:2100,uren:[4,8]},5:{z:[11.5,99],doel:14,top:2900,dagtop:2500,uren:[4,10],lang:.5,t5:1,t4:.5,gl:true,vf:true},
 6:{z:[12,99],doel:15,top:3000,dagtop:2600,uren:[4,10],lang:.5,t5:1,t4:.4,gl:true,vf:true}};
// lang = zoveel van de dagen tussen de hutten (dus zonder de eerste en laatste) moeten minstens 7 uur duren; gl en vf = gletsjer en klettersteig horen vanzelf bij dit niveau
const niveau=T=>({T,min:NIV[T].uren[0],max:NIV[T].uren[1],gl:!!NIV[T].gl,vf:!!NIV[T].vf});
const last=d=>d.t+d.up/300+(d.hi-2000)/500+(d.T||2)-2;
// t5 = minstens zoveel dagen op het gekozen niveau, t4 = deel van de dagen dat hoogstens één T lager is (alleen bij T5 en T6)
// en hoeveel dagen moeten minstens die T hebben?
const zwaar=(T,N)=>T>4?{top:N<5?1:NIV[T].t5,bijna:Math.ceil(N*NIV[T].t4)}:T>2?{top:N<5?1:2,bijna:0}:{top:1,bijna:0};
function Tochtzoeker(vakken){
 const P={},R=[];for(const v of vakken)for(const h of [...v.s,...v.h])P[h.i]=h;
 for(const v of vakken)for(const r of v.r){if(!P[r.a]||!P[r.b])continue;if(!r.L){let a=0,b=0;r.L=[];for(let k=0;k<r.g.length;k+=2){a+=r.g[k];b+=r.g[k+1];r.L.push([a/1e5,b/1e5])}r.H=som(r.e);r.dal=!!P[r.a].k}r.id=R.length;R.push(r)}
 // topdagen per hut
 const TK={};for(const v of vakken)for(const r of v.k||[]){if(!P[r.a]||!P[r.b])continue;if(!r.L){let a=0,b=0;r.L=[];for(let k=0;k<r.g.length;k+=2){a+=r.g[k];b+=r.g[k+1];r.L.push([a/1e5,b/1e5])}r.H=som(r.e)}r.id=R.length+1e5+(r.nr=(Tochtzoeker.nr=(Tochtzoeker.nr||0)+1)%8e5);(TK[r.a]=TK[r.a]||[]).push(r)}
 const een=Object.values(P)[0],mx=111320*Math.cos((een?een.la:46.5)*Math.PI/180),afst=(a,b)=>Math.hypot((a.la-b.la)*my,(a.lo-b.lo)*mx);
 // vakjes van 50 m langs de lijn, om te zien of twee dagen over hetzelfde pad gaan
 const V=new Map();
 function vak(r){let s=V.get(r.id);if(s)return s;s=[];for(let i=1;i<r.L.length;i++){const a=r.L[i-1],b=r.L[i],n=Math.max(1,Math.ceil(Math.hypot((a[0]-b[0])*my,(a[1]-b[1])*mx)/25));for(let k=0;k<n;k++){const y=(a[0]+(b[0]-a[0])*k/n)*my,x=(a[1]+(b[1]-a[1])*k/n)*mx;s.push(Math.round(x/50)*1e6+Math.round(y/50))}}
  const ring=new Set();for(const c of s)for(const d of [0,1,-1,1e6,-1e6])ring.add(c+d);s={p:s,ring};V.set(r.id,s);return s}
 const kader=r=>r.K||(r.K=r.L.reduce((k,[a,b])=>[Math.min(k[0],a),Math.min(k[1],b),Math.max(k[2],a),Math.max(k[3],b)],[99,99,0,0]));
 // km van r die ook in q zit
 const DU=new Map(),dub1=(r,q)=>{if(r===q)return r.km;const c=kader(r),d=kader(q),e=.001;if(c[0]>d[2]+e||d[0]>c[2]+e||c[1]>d[3]+e||d[1]>c[3]+e)return 0;const k=r.id*1e6+q.id;let v=DU.get(k);if(v===undefined){const a=vak(r),b=vak(q);let n=0;for(const c of a.p)if(b.ring.has(c))n++;v=n/(a.p.length||1)*r.km;DU.set(k,v)}return v};
 const dubbel=(A,B)=>{let t=0;for(const x of A.st)for(const y of B.st)t+=dub1(x.r,y.r);return t};
 const keer=(r,a)=>r.a===a?{r,n:r.b,t:r.t,up:r.up,dn:r.dn,om:0}:{r,n:r.a,t:r.u,up:r.dn,dn:r.up,om:1};
 const sam=st=>{const o={st,v:0,d:0,lg:0,t:0,km:0,up:0,dn:0,T:0,gl:0,vf:0,onb:0,weg:0,hi:0,b:st[st.length-1].n};for(const s of st){const r=s.r;o.t+=s.t;o.km+=r.km;o.up+=s.up;o.dn+=s.dn;o.T=Math.max(o.T,r.T);o.hi=Math.max(o.hi,r.hi||(r.hi=Math.max(...r.H)));o.gl|=r.gl||0;o.vf|=r.vf||0;o.onb+=r.km*(r.k||0);o.v+=r.v||0;o.lg+=r.lg===undefined?r.lg=r.km*r.H.filter(h=>h<1500).length/r.H.length:r.lg;o.d+=r.d||0;o.weg+=r.km*(r.w||0)}return o};
 const bustijd=(a,b)=>a===b?[0,1]:P[a].b[b]||null;
 const BU={};for(const r of R){(BU[r.a]=BU[r.a]||[]).push(r);if(r.a!==r.b)(BU[r.b]=BU[r.b]||[]).push(r)}
 const hus=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
 function zoek(eis,starts,ms=1200){
  const E={...standaard,...eis},berg=E.soort==='berg',klim=E.soort!=='hut',g0=GR.indexOf(E.graad),K=berg?E.dagen-2:klim?E.toppen:0,opG=Math.ceil(K/2);if(berg)E.rond=true;
  const B=berg?{...BERG,hut:1600,dal:{v:2,d:5,weg:4},tocht:9,laag:14}:E.los||E.dalvrij?{...BERG,...RUIM}:E.T>4?BERG5:BERG,eind=Date.now()+ms,kl=Math.min(E.min,1.5),mag=r=>(klim||!r.alp)&&(berg||r.T<=E.T&&(E.gl||!r.gl)&&(E.vf||!r.vf)),max=berg?8.5:E.max;
  const slaap=h=>(P[h].s||E.biv&&P[h].bv)&&P[h].e>=B.hut,dalOk=r=>(r.v||0)<=B.dal.v&&(r.d||0)<=B.dal.d&&(r.w||0)*r.km<=B.dal.weg,Q=E.los||klim?{top:0,bijna:0}:zwaar(E.T,E.dagen); // los: alleen voor de controle met bekende tochten
  const buren={},bij=a=>buren[a]||(buren[a]=(BU[a]||[]).filter(r=>!r.dal&&mag(r)&&(r.v||0)<=B.dag.v&&(r.d||0)<=B.dag.d).map(r=>keer(r,a)));
  // van en naar het dal; die dagen mogen korter, want je moet ook nog reizen
  const uitM={},uit=h=>uitM[h]||(uitM[h]=(BU[h]||[]).filter(r=>r.dal&&mag(r)).map(r=>keer(r,h)).filter(s=>s.t<=max&&s.t>=kl&&dalOk(s.r)).map(s=>sam([s])));
  const heen=s=>(BU[s]||[]).filter(mag).map(r=>keer(r,s)).filter(x=>slaap(x.n)&&(!berg||TK[x.n])&&x.t<=max&&x.t>=kl&&dalOk(x.r)).map(x=>sam([x]));
  // dagen van hut naar hut: de snelste weg, hooguit langs twee andere hutten
  const dagM={};
  function dag(h){if(dagM[h])return dagM[h];const best={};const loop=(a,t,st)=>{for(const s of bij(a)){const n=s.n,tt=t+s.t;if(tt>E.max||n===h||st.some(x=>x.n===n)||best[n]&&best[n].t<=tt)continue;
     if(st.some(x=>dub1(s.r,x.r)>.6))continue;const q=[...st,s];best[n]={t:tt,st:q};if(q.length<3)loop(n,tt,q)}};loop(h,0,[]);
   if(berg)return dagM[h]=topdag(h);
   return dagM[h]=Object.entries(best).filter(([n,b])=>slaap(n)&&b.t>=E.min&&afst(P[n],P[h])>500).map(([,b])=>sam(b.st)).filter(d=>d.v<=B.dag.v&&d.d<=B.dag.d).concat(klim?topdag(h):[])}
  // een dag met een top: terug naar dezelfde hut, of over de top naar een andere
  const topdag=h=>(TK[h]||[]).filter(r=>GR.indexOf(r.gr[0])<=g0&&slaap(r.b)&&(!berg||r.b===h)&&r.t<=11&&r.te>=(berg?3000:2800)).map(r=>({...sam([{r,n:r.b,t:r.t,up:r.up,dn:r.dn,om:0}]),top:{n:r.top,e:r.te,g:r.gr,p:r.tp,id:r.id}}));
  const past=(d,ds)=>berg||ds.every(x=>x.top&&d.top?x.b===d.b||dubbel(d,x)<.6*Math.min(d.km,x.km):x.top||d.top?dubbel(d,x)<Math.max(3,.6*Math.min(d.km,x.km)):dubbel(d,x)<Math.max(2,.25*Math.min(d.km,x.km)));
  // zware dagen eerst proberen: die zijn zeldzaam
  const tel=(ds,T)=>{let n=0;for(const x of ds)if(x.T>=T)n++;return n},volg=a=>a.map(d=>[Math.random()+(E.T>3?.5*(d.T>=E.T)+.3*(d.T>=E.T-1)+.12*Math.max(0,last(d)-7):0),d]).sort((x,y)=>y[0]-x[0]).map(x=>x[1]);
  const L=NIV[E.T],past2=t=>t.z>=L.z[0]&&t.z<=L.z[1]&&t.top>=L.top&&t.dagtop>=L.dagtop&&t.lang>=(L.lang||0)*(t.d.length-2);
  // genoeg toppen, en minstens de helft op de gekozen graad; elke top maar één keer
  const nt=ds=>ds.reduce((n,x)=>n+!!x.top,0),ng=ds=>ds.reduce((n,x)=>n+(x.top&&gr(x)===g0?1:0),0),kan=(ds,nog)=>{const a=nt(ds);return a<=K&&a+nog>=K&&ng(ds)+Math.min(nog,K-a)>=opG};
  const zelfde=(d,ds)=>d.top&&ds.some(x=>x.top&&x.top.n===d.top.n),zw=d=>gr(d)*100+d.t;
  const gevonden=new Map(),N=E.dagen;let klaar=true;
  const ga0=(s,tot)=>{const ga=(ds,ben)=>{if(Date.now()>tot){klaar=false;return}const hier=ds[ds.length-1].b,over=N-ds.length;
    // genoeg zware dagen, of nog genoeg dagen over om daaraan te komen?
    if(tel(ds,E.T)+over<Q.top||tel(ds,E.T-1)+over<Q.bijna)return;
    if(klim&&!kan(ds,N-1-ds.length))return;
    if(ds.length===N-1){for(const d of uit(hier)){const bt=bustijd(s,d.b);if(E.rond?d.b!==s:!bt||bt[0]>E.bus)continue;if(!past(d,ds))continue;const al=[...ds,d];if(tel(al,E.T)<Q.top||tel(al,E.T-1)<Q.bijna)continue;const t=maak(s,al,bt,E.T,E);if(t.gem<B.gem||!E.los&&(t.dal+t.asfalt>Math.max(B.tocht,N*B.perdag)||t.laag>Math.max(B.laag,N*B.laag/5)||!klim&&!past2(t)))continue;const k=ben.join()+al.map(x=>x.top?x.top.n:'').join('|'),o=gevonden.get(k);if(!o||t.score>o.score)gevonden.set(k,t)}return}
    for(const d of volg(dag(hier))){if(ben.includes(d.b)&&!(d.top&&d.b===hier)||zelfde(d,ds)||!past(d,ds))continue;
     // bij een vaste hut eerst de makkelijke toppen, dan de zware
     if(berg&&ds[ds.length-1].top&&zw(d)<zw(ds[ds.length-1]))continue;
     // te ver van het dal om in de dagen die over zijn nog terug te komen
     if(afst(P[d.b],P[s])>(over-1)*16000+28000)continue;ga([...ds,d],[...ben,d.b])}};
   for(const d of volg(heen(s)))ga([d],[d.b])};
  const S=hus(starts.filter(s=>P[s]));S.forEach((s,i)=>{const nu=Date.now();if(nu<eind)ga0(s,nu+(eind-nu)/Math.max(1,(S.length-i)*.35));else klaar=false});
  return {alle:[...gevonden.values()].sort((a,b)=>b.score-a.score),klaar}}
 // score van 0 tot 100 met de redenen erbij
 function maak(s,d,bt,TT,E={}){
  const klim=E.soort&&E.soort!=='hut',tops=d.filter(x=>x.top);
  const e=d[d.length-1].b,som=k=>d.reduce((a,x)=>a+x[k],0),km=som('km'),t=som('t'),g=t/d.length,bus=bt[0],hutten=d.slice(0,-1).map(x=>x.b);
  let dub=0;for(let i=0;i<d.length;i++)for(let j=0;j<i;j++)if(!(d[i].top&&d[j].top)&&E.soort!=='berg')dub+=dubbel(d[i],d[j]);
  // ruimte binnen de lijn: 1 = cirkel, 0 = heen en weer of zigzag
  const pt=[];for(const x of d)for(const q of x.st){const L=q.om?[...q.r.L].reverse():q.r.L;for(let i=0;i<L.length;i+=3)pt.push([L[i][1]*mx,L[i][0]*my])}
  let op=0,om=0,ver=1;for(let i=0;i<pt.length;i++){const a=pt[i],b=pt[(i+1)%pt.length];op+=(a[0]-pt[0][0])*(b[1]-pt[0][1])-(b[0]-pt[0][0])*(a[1]-pt[0][1]);om+=Math.hypot(a[0]-b[0],a[1]-b[1]);ver=Math.max(ver,Math.hypot(a[0]-pt[0][0],a[1]-pt[0][1]))}
  const ruim=Math.min(1,Math.abs(op)/2*4*Math.PI/(om*om)/.45),vorm=s===e?'rond':afst(P[s],P[e])/ver<.6?'hoef':'lijn';
  const sp=Math.sqrt(d.reduce((a,x)=>a+(x.t-g)**2,0)/d.length),eerste=Math.max(0,d[0].t-g);
  // deel dat hoog in de bergen loopt: boven 1900 m, of bij lage hutten niet veel lager dan de hutten zelf
  // (maar nooit onder 1300 m)
  const gem=hutten.reduce((a,h)=>a+P[h].e,0)/hutten.length,grens=Math.min(1900,Math.max(1300,gem-250));let hoog=0;
  for(const x of d)for(const q of x.st){let n=0;for(const v of q.r.H)if(v>grens)n++;hoog+=q.r.km*n/q.r.H.length/km}
  const z=d.reduce((a,x)=>a+last(x),0)/d.length,top=Math.max(...d.map(x=>x.hi)),dagtop=som('hi')/d.length,af=(NIV[TT]||NIV[5]).doel-z;
  const pnt={vorm:(s===e?18:vorm==='hoef'?15:8)+12*ruim,bus:-bus*.1-(bt[1]?0:5),dubbel:-90*dub/km,balans:20-7*sp,eerste:-4*eerste,hoog:35*hoog,dal:-7*som('v')-5*(som('d')-som('v'))-1.2*som('lg'),niveau:15-8*(TT>4?Math.max(0,af):Math.abs(af))+12*d.filter(x=>x.T>=TT).length/d.length+8*d.filter(x=>x.T>=TT-1).length/d.length,weg:-25*som('weg')/km-10*som('onb')/km,lang:TT>4?12*d.filter(x=>x.t>=7).length/d.length:0,vraag:-3*hutten.filter(h=>P[h].t).length-2*hutten.filter(h=>P[h].bv).length};
  if(klim){const g0=GR.indexOf(E.graad),n=tops.length;pnt.niveau=20*tops.filter(x=>gr(x)===g0).length/n+Math.min(22,Math.max(0,(tops.reduce((a,x)=>a+x.top.e,0)/n-2500)/50));pnt.lang=0;pnt.eerste=0;if(E.soort==='berg'){pnt.vorm=25;pnt.balans=12}else{pnt.balans=15-4*sp;pnt.niveau+=4*tops.filter((x,i)=>x.b!==(d[d.indexOf(x)-1]||{}).b).length/n}}
  const score=Math.max(0,Math.min(100,10+Object.values(pnt).reduce((a,b)=>a+b,0)));
  return {s,e,d,bus,recht:bt[1],km,t,up:som('up'),dn:som('dn'),T:Math.max(...d.map(x=>x.T)),onb:som('onb')/km,gl:d.some(x=>x.gl),vf:d.some(x=>x.vf),dub,ruim,vorm,gem,z,lang:d.filter(x=>x.t>=7).length,top,dagtop,dal:som('d'),asfalt:som('weg'),laag:som('lg'),dorp:som('v'),toppen:tops.map(x=>x.top),soort:E.soort||'hut',score,pnt,hutten}}
 return {P,zoek}}
// willekeurig uit de beste: hoe hoger de score, hoe meer kans; niet wat je net al zag
Tochtzoeker.kies=(alle,gezien=[])=>{if(!alle.length)return null;let p=alle.filter((t,i)=>i<40&&t.score>=alle[0].score-15);const n=p.filter(t=>!gezien.includes(Tochtzoeker.naam(t)));if(n.length)p=n;
 const g=p.map(t=>Math.exp((t.score-alle[0].score)/8));let r=Math.random()*g.reduce((a,b)=>a+b,0);for(let i=0;i<p.length;i++)if((r-=g[i])<=0)return p[i];return p[0]};
Tochtzoeker.naam=t=>t.hutten.join()+t.toppen.map(x=>x.n).join('|');
Tochtzoeker.standaard=standaard;Tochtzoeker.BERG=BERG;Tochtzoeker.BERG5=BERG5;Tochtzoeker.NIV=NIV;Tochtzoeker.niveau=niveau;Tochtzoeker.zwaar=zwaar;
Tochtzoeker.rondom=k=>{const [x,y]=k.split('_').map(Number),o=[];for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)o.push((x+i)+'_'+(y+j));return o};
if(typeof module!=='undefined')module.exports=Tochtzoeker;else w.Tochtzoeker=Tochtzoeker;
})(typeof window!=='undefined'?window:globalThis);
