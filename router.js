// Path router in the browser: decodes z13 vector tiles (own path layer + OpenFreeMap roads), builds a graph and runs Dijkstra on walking time (DIN, with elevation).
(function(){
const Z=13,EXT=4096;
// --- minimal protobuf / MVT decoder (lines, and points for place names) ---
function rd(buf){let p=0;const u=new Uint8Array(buf);
 const varint=()=>{let r=0,s=0,b;do{b=u[p++];r+=(b&0x7f)*Math.pow(2,s);s+=7}while(b&0x80);return r};
 return {u,get p(){return p},set p(v){p=v},varint,
  bytes(){const n=varint(),s=p;p+=n;return [s,p]},
  skip(t){if(t===0)varint();else if(t===1)p+=8;else if(t===2){const n=varint();p+=n}else if(t===5)p+=4}};}
const td=new TextDecoder();
function decode(buf,want){
 const r=rd(buf),u=r.u,out={};
 while(r.p<u.length){const k=r.varint(),f=k>>3,t=k&7;
  if(f===3&&t===2){const [s,e]=r.bytes();const L=layer(buf,s,e,want);if(L)out[L.name]=L}else r.skip(t)}
 return out}
function layer(buf,s,e,want){
 const r=rd(buf);r.p=s;const u=r.u;let name='',keys=[],vals=[],feats=[],ext=4096;
 while(r.p<e){const k=r.varint(),f=k>>3,t=k&7;
  if(f===1){const [a,b]=r.bytes();name=td.decode(u.subarray(a,b));if(want&&!want.includes(name))return null}
  else if(f===2){const [a,b]=r.bytes();feats.push([a,b])}
  else if(f===3){const [a,b]=r.bytes();keys.push(td.decode(u.subarray(a,b)))}
  else if(f===4){const [a,b]=r.bytes();vals.push(value(buf,a,b))}
  else if(f===5)ext=r.varint();else r.skip(t)}
 return {name,ext,features:feats.map(([a,b])=>feature(buf,a,b,keys,vals)).filter(x=>x)}}
function value(buf,s,e){const r=rd(buf);r.p=s;let v=null;
 while(r.p<e){const k=r.varint(),f=k>>3,t=k&7;
  if(f===1){const [a,b]=r.bytes();v=td.decode(r.u.subarray(a,b))}
  else if(f===2){v=new DataView(buf,r.p,4).getFloat32(0,true);r.p+=4}
  else if(f===3){v=new DataView(buf,r.p,8).getFloat64(0,true);r.p+=8}
  else if(f===4||f===5){v=r.varint()}else if(f===6){const n=r.varint();v=(n>>>1)^-(n&1)}else if(f===7){v=!!r.varint()}else r.skip(t)}
 return v}
function feature(buf,s,e,keys,vals){const r=rd(buf);r.p=s;let type=0,tags=[],geom=null;
 while(r.p<e){const k=r.varint(),f=k>>3,t=k&7;
  if(f===2){const [a,b]=r.bytes();const q=rd(buf);q.p=a;while(q.p<b)tags.push(q.varint())}
  else if(f===3)type=r.varint();
  else if(f===4){const [a,b]=r.bytes();geom=[a,b]}else r.skip(t)}
 if((type!==2&&type!==1)||!geom)return null;
 const props={};for(let i=0;i<tags.length;i+=2)props[keys[tags[i]]]=vals[tags[i+1]];
 const q=rd(buf);q.p=geom[0];const lines=[];let x=0,y=0,cur=null;
 while(q.p<geom[1]){const c=q.varint(),id=c&7,n=c>>3;
  for(let i=0;i<n;i++){if(id===7)break;const dx=q.varint(),dy=q.varint();x+=(dx>>>1)^-(dx&1);y+=(dy>>>1)^-(dy&1);
   if(id===1){cur=[[x,y]];lines.push(cur)}else cur.push([x,y])}}
 return {props,lines}}
// --- tiles ---
const cache={};let ofmTpl=null;
async function ofm(){if(!ofmTpl){const j=await (await fetch('https://tiles.openfreemap.org/planet')).json();ofmTpl=j.tiles[0]}return ofmTpl}
async function getTile(base,z,x,y){const key=base+z+'/'+x+'/'+y;
 if(!cache[key])cache[key]=(async()=>{let url;
  if(base==='o')url=window.__BASE+'o/'+z+'/'+x+'/'+y+'.pbf';else url=(await ofm()).replace('{z}',z).replace('{x}',x).replace('{y}',y);
  const r=await fetch(url);if(!r.ok)return {};return decode(await r.arrayBuffer(),base==='o'?['path','aerial']:base==='p'?['poi']:['transportation','place'])})();
 cache[key].catch(()=>delete cache[key]);return cache[key]}
const lon2x=lo=>(lo+180)/360*Math.pow(2,Z)*EXT;
const lat2y=la=>{const r=la*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*Math.pow(2,Z)*EXT};
const x2lon=x=>x/(Math.pow(2,Z)*EXT)*360-180;
const y2lat=y=>{const n=Math.PI-2*Math.PI*y/(Math.pow(2,Z)*EXT);return 180/Math.PI*Math.atan(0.5*(Math.exp(n)-Math.exp(-n)))};
const ROADS={primary:4,secondary:3,tertiary:2.2,minor:1.4,service:1.3,unclassified:1.4,residential:1.4,living_street:1.3,pedestrian:1.2,track:1.05};
// opt.weg (de schets): langs de weg lopen mag, bijvoorbeeld naar een bushalte. Wegen tellen maar licht zwaarder dan een pad,
// en een tunnel van een gewone weg mag mee (klasse 'tunnel', de schets waarschuwt ervoor). Zonder opt.weg blijft alles als voorheen.
const VOET=new Set(['footway','cycleway','steps','pedestrian']); // van de paden van OpenFreeMap alleen deze (in het dorp); bergpaden komen uit o/, met hun moeilijkheid
const ROADW={primary:1.6,secondary:1.4,tertiary:1.2,minor:1.1,service:1.1,unclassified:1.1,residential:1.1,living_street:1.05,pedestrian:1,track:1.05,path:1.05},TUNW=1.5;
const MAXKM=20;
const SACF=[1,1,1,1.05,1.15,1.3,1.6];
const mpuAt=la=>40075016.7*Math.cos(la*Math.PI/180)/(Math.pow(2,Z)*EXT);
// Liften voor wandelaars: rijtijd = wachten + lengte / snelheid (m/s). Sleepliften en goederenliften doen niet mee.
const LIFT={cable_car:5,gondola:5,mixed_lift:4,chair_lift:2.5},LWAIT=0.1,LLINK=200;
// Met opt.weg (de schets) komen de wegen uit de tegels van z14: daarin staan ook de rijstroken van parkeerplaatsen, voetpaden
// en kleine wegen die in z13 ontbreken. De vier tegels worden omgerekend naar de z13-tegel eromheen (halve eenheden).
function wegen14(x,y){const key='b14/'+x+'/'+y;if(!cache[key])cache[key]=Promise.all([0,1].flatMap(i=>[0,1].map(j=>getTile('b',Z+1,2*x+i,2*y+j).then(t=>[i,j,t])))).then(T=>{const F=[];
  for(const [i,j,t] of T)for(const ft of t.transportation?.features||[])F.push({props:ft.props,lines:ft.lines.map(ln=>ln.map(([px,py])=>[(i*EXT+px)/2,(j*EXT+py)/2]))});return {transportation:{features:F}}});
 cache[key].catch(()=>delete cache[key]);return cache[key]}
// Graph of all paths and roads in a block of tiles. adj[p] = [q, length m, factor, sac, class] (lift: + hours, name, kind).
async function graph(x0,x1,y0,y1,mpu,lift,weg){
 const jobs=[];for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++){jobs.push(getTile('o',Z,x,y).then(t=>[x,y,'o',t]));jobs.push((weg?wegen14(x,y):getTile('b',Z,x,y)).then(t=>[x,y,'b',t]))}
 const tiles=await Promise.all(jobs);
 const G=3,idx=new Map(),NX=[],NY=[],adj=[];
 const node=(x,y)=>{const k=Math.round(x/G)+','+Math.round(y/G);let i=idx.get(k);if(i===undefined){i=NX.length;idx.set(k,i);NX.push(x);NY.push(y);adj.push([])}return i};
 const add=(lines,ox,oy,f,s,c)=>{for(const ln of lines){let p=null;for(const [px,py] of ln){if(px<-64||py<-64||px>EXT+64||py>EXT+64){p=null;continue}
   const q=node(ox+px,oy+py);if(p!==null&&p!==q){const l=Math.hypot(NX[p]-NX[q],NY[p]-NY[q])*mpu;adj[p].push([q,l,f,s,c]);adj[q].push([p,l,f,s,c])}p=q}}};
 for(const [x,y,src,t] of tiles){const ox=x*EXT,oy=y*EXT;
  if(src==='o'&&t.path)for(const ft of t.path.features){const s=ft.props.s|0,c=ft.props.c;add(ft.lines,ox,oy,(c==='ferrata'?1.6:c==='steps'?1.1:c==='track'?1.05:1)*SACF[s],s,c)}
  if(src==='b'&&t.transportation)for(const ft of t.transportation.features){const c=ft.props.class,tu=ft.props.brunnel==='tunnel';if(!(weg?ROADW:ROADS)[c]||c==='track'||(tu&&!weg)||c==='path'&&!VOET.has(ft.props.subclass))continue;add(ft.lines,ox,oy,weg?ROADW[c]*(tu?TUNW:1):ROADS[c],0,tu?'tunnel':'road')}}
 if(!NX.length)throw new Error('geen');
 knoop(NX,NY,adj,mpu);
 if(lift)lifts(tiles,x0,x1,y0,y1,mpu,NX,NY,adj);
 // connected parts, so that a loose bit of path is not chosen as start or end
 const comp=new Int32Array(NX.length).fill(-1),size=[];
 for(let i=0;i<NX.length;i++){if(comp[i]>=0)continue;const c=size.length,st=[i];comp[i]=c;let L=0;while(st.length){const u=st.pop();for(const e of adj[u]){L+=e[1]/2;if(comp[e[0]]<0){comp[e[0]]=c;st.push(e[0])}}}size.push(L)}
 return {NX,NY,adj,comp,size,mpu}}
// Losse eindjes vastknopen: een pad dat ophoudt vlak naast een ander pad of een weg (hoogstens KNOOP m) wordt eraan verbonden.
// De wegen van OpenFreeMap zijn vereenvoudigd, waardoor het punt waar een pad op de weg uitkomt soms uit de weg verdwenen is;
// ook in OpenStreetMap zelf sluit een pad soms net niet aan. We verbinden het eindje met beide punten van het dichtstbijzijnde stuk.
const KNOOP=10;
function knoop(NX,NY,adj,mpu){const tol=KNOOP/mpu,C=64,grid=new Map(),key=(x,y)=>Math.floor(x/C)+','+Math.floor(y/C);
 for(let u=0;u<NX.length;u++)for(const e of adj[u]){const v=e[0];if(v<u||e[4]==='lift')continue;
  const x0=Math.floor((Math.min(NX[u],NX[v])-tol)/C),x1=Math.floor((Math.max(NX[u],NX[v])+tol)/C),y0=Math.floor((Math.min(NY[u],NY[v])-tol)/C),y1=Math.floor((Math.max(NY[u],NY[v])+tol)/C);
  if((x1-x0+1)*(y1-y0+1)>400)continue;for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++){const k=x+','+y;let L=grid.get(k);if(!L)grid.set(k,L=[]);L.push([u,e])}}
 const los=[];for(let p=0;p<NX.length;p++)if(adj[p].length===1)los.push(p);
 for(const p of los){const px=NX[p],py=NY[p],buur=adj[p][0][0];let best=null,bd=tol;
  for(const [u,e] of grid.get(key(px,py))||[]){const v=e[0];if(u===p||v===p||u===buur&&v===buur)continue;
   const dx=NX[v]-NX[u],dy=NY[v]-NY[u],L=dx*dx+dy*dy,f=L?Math.max(0,Math.min(1,((px-NX[u])*dx+(py-NY[u])*dy)/L)):0,d=Math.hypot(NX[u]+f*dx-px,NY[u]+f*dy-py);
   if(d<bd){bd=d;best=[u,e]}}
  if(!best)continue;const [u,e]=best;
  for(const q of [u,e[0]]){if(q===buur)continue;const l=Math.hypot(NX[q]-px,NY[q]-py)*mpu;adj[p].push([q,l,e[2],e[3],e[4]]);adj[q].push([p,l,e[2],e[3],e[4]])}}}
// Liften toevoegen: de stukken van één lift liggen in verschillende tegels; die worden samengevoegd (zelfde soort en naam,
// een eindpunt van het ene stuk ligt op het andere). De twee verste punten zijn de stations. Elk station wordt met een
// kort stuk lopen (hoogstens LLINK m) verbonden met het dichtstbijzijnde pad. Ligt een station aan de rand van het
// geladen gebied, dan is de lift niet helemaal bekend en doet hij niet mee.
function liftGroups(tiles,x0,x1,y0,y1,mpu){
 const P=[];for(const [x,y,src,t] of tiles){if(src!=='o'||!t.aerial)continue;const ox=x*EXT,oy=y*EXT;
  for(const ft of t.aerial.features){const c=ft.props.c;if(!LIFT[c])continue;for(const ln of ft.lines)if(ln.length>1)P.push({c,n:ft.props.n||'',q:ln.map(([px,py])=>[ox+px,oy+py])})}}
 if(!P.length)return [];
 const on=(p,q)=>{for(let i=0;i+1<q.length;i++){const [ax,ay]=q[i],dx=q[i+1][0]-ax,dy=q[i+1][1]-ay,L=dx*dx+dy*dy,f=L?Math.max(0,Math.min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L)):0;
  if(Math.hypot(ax+f*dx-p[0],ay+f*dy-p[1])<6)return true}return false};
 const up=P.map((_,i)=>i),fd=i=>up[i]===i?i:(up[i]=fd(up[i]));
 for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const a=P[i],b=P[j];if(a.c!==b.c||a.n!==b.n)continue;
  if(on(a.q[0],b.q)||on(a.q[a.q.length-1],b.q)||on(b.q[0],a.q)||on(b.q[b.q.length-1],a.q))up[fd(i)]=fd(j)}
 const grp=new Map();P.forEach((p,i)=>{const k=fd(i);if(!grp.has(k))grp.set(k,{c:p.c,n:p.n,q:[]});grp.get(k).q.push(...p.q)});
 const X0=x0*EXT,X1=(x1+1)*EXT,Y0=y0*EXT,Y1=(y1+1)*EXT,rand=p=>p[0]<X0+80||p[0]>X1-80||p[1]<Y0+80||p[1]>Y1-80,out=[];
 for(const g of grp.values()){const far=a=>g.q.reduce((m,p)=>Math.hypot(p[0]-a[0],p[1]-a[1])>Math.hypot(m[0]-a[0],m[1]-a[1])?p:m,a);
  const A=far(g.q[0]),B=far(A);if(rand(A)||rand(B))continue;const L=Math.hypot(A[0]-B[0],A[1]-B[1])*mpu;if(L<100)continue;
  out.push({c:g.c,n:g.n,A,B,L,h:LWAIT+L/LIFT[g.c]/3600})}
 return out}
function lifts(tiles,x0,x1,y0,y1,mpu,NX,NY,adj){const G=liftGroups(tiles,x0,x1,y0,y1,mpu);if(!G.length)return;
 // per los stuk padennet het dichtstbijzijnde punt, zodat een station niet alleen aan een los stukje pad hangt
 const N0=NX.length,cp=new Int32Array(N0).fill(-1);let nc=0;
 for(let i=0;i<N0;i++){if(cp[i]>=0)continue;const st=[i];cp[i]=nc;while(st.length){const u=st.pop();for(const e of adj[u])if(cp[e[0]]<0){cp[e[0]]=nc;st.push(e[0])}}nc++}
 const near=p=>{const m=new Map(),lim=LLINK/mpu;for(let i=0;i<N0;i++){if(!adj[i].length)continue;const k=Math.hypot(NX[i]-p[0],NY[i]-p[1]);if(k<lim){const b=m.get(cp[i]);if(!b||k<b[1])m.set(cp[i],[i,k])}}return [...m.values()].map(([i,k])=>[i,k*mpu])};
 for(const {c,n,A,B,L,h} of G){
  const ka=near(A),kb=near(B);if(!ka.length||!kb.length)continue;
  const sa=NX.length;NX.push(A[0]);NY.push(A[1]);adj.push([]);const sb=NX.length;NX.push(B[0]);NY.push(B[1]);adj.push([]);
  for(const [st,K] of [[sa,ka],[sb,kb]])for(const [k,d] of K){adj[st].push([k,d,1,0,'loop']);adj[k].push([st,d,1,0,'loop'])}
  adj[sa].push([sb,L,1,0,'lift',h,n,c]);adj[sb].push([sa,L,1,0,'lift',h,n,c])}}
// --- liften rond een punt (r km): [{n, c, a: [lat,lon], b: [lat,lon], km, t (uur), d (m van het punt tot de kabel)}], dichtstbij eerst ---
async function liftsNear(a,r=4){const x=lon2x(a[0]),y=lat2y(a[1]),mpu=mpuAt(a[1]),m=r*1000/mpu,fl=v=>Math.floor(v/EXT);
 const x0=fl(x-m),x1=fl(x+m),y0=fl(y-m),y1=fl(y+m),jobs=[];
 for(let tx=x0;tx<=x1;tx++)for(let ty=y0;ty<=y1;ty++)jobs.push(getTile('o',Z,tx,ty).then(t=>[tx,ty,'o',t]));
 const ll=p=>[y2lat(p[1]),x2lon(p[0])];
 return liftGroups(await Promise.all(jobs),x0,x1,y0,y1,mpu).map(g=>{const dx=g.B[0]-g.A[0],dy=g.B[1]-g.A[1],f=Math.max(0,Math.min(1,((x-g.A[0])*dx+(y-g.A[1])*dy)/(dx*dx+dy*dy)));
  return {n:g.n,c:g.c,a:ll(g.A),b:ll(g.B),km:g.L/1000,t:g.h,d:Math.hypot(g.A[0]+f*dx-x,g.A[1]+f*dy-y)*mpu}}).sort((p,q)=>p.d-q.d)}
// Nearest point on an edge, per connected part: Map part -> {d (m), p, e, f, x, y}
function nearest(g,x,y,max){const {NX,NY,adj,comp,mpu}=g,out=new Map(),lim=max/mpu;
 for(let p=0;p<NX.length;p++)for(const e of adj[p]){const q=e[0];if(q<p||e[4]==='lift')continue;
  const ax=NX[p],ay=NY[p],dx=NX[q]-ax,dy=NY[q]-ay,L=dx*dx+dy*dy;const f=L?Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/L)):0;
  const px=ax+f*dx,py=ay+f*dy,d=Math.hypot(px-x,py-y);if(d>lim)continue;
  const b=out.get(comp[p]);if(!b||d*mpu<b.d)out.set(comp[p],{d:d*mpu,p,e,f,x:px,y:py})}
 return out}
// Split the edge at the found point, so a route starts exactly there and not at the next bend.
function split(g,n){const {NX,NY,adj}=g,i=NX.length,[q,l,f,s,c]=n.e;NX.push(n.x);NY.push(n.y);
 const a=l*n.f,b=l-a;adj.push([[n.p,a,f,s,c],[q,b,f,s,c]]);adj[n.p].push([i,a,f,s,c]);adj[q].push([i,b,f,s,c]);return i}
// --- nearest path to a clicked point: [lng,lat] on the path and the distance in m ---
async function snap(a,max=1500){
 const x=lon2x(a[0]),y=lat2y(a[1]),mpu=mpuAt(a[1]);
 for(const r of [400,max]){const m=r/mpu,fl=v=>Math.floor(v/EXT);
  let g;try{g=await graph(fl(x-m),fl(x+m),fl(y-m),fl(y+m),mpu)}catch(e){if(e.message==='geen')continue;throw e}
  let best=null;for(const [c,n] of nearest(g,x,y,r)){const k=n.d+(g.size[c]<1000?300:0);if(!best||k<best.k)best={k,n}}
  if(best)return {lo:x2lon(best.n.x),la:y2lat(best.n.y),d:best.n.d}}
 throw new Error('geenpad')}
// --- name of the village or hamlet near a point (within 1.5 km), or '' ---
async function place(a){const x=lon2x(a[0]),y=lat2y(a[1]),mpu=mpuAt(a[1]);const tx=Math.floor(x/EXT),ty=Math.floor(y/EXT);
 const MAX={city:1500,town:1500,village:1500,hamlet:600,suburb:600,neighbourhood:300,isolated_dwelling:200};let best=null;
 const t=await getTile('b',Z,tx,ty);
 for(const ft of t.place?t.place.features:[]){const m=MAX[ft.props.class];if(!m||!ft.props.name)continue;const [px,py]=ft.lines[0][0];
  const d=Math.hypot(tx*EXT+px-x,ty*EXT+py-y)*mpu;if(d<m&&(!best||d/m<best.k))best={k:d/m,n:ft.props.name}}
 return best?best.n:''}
// --- dorpen en gehuchten binnen r km van een punt: [{n, lo, la, c, d (km)}], dichtstbij eerst ---
async function places(a,r=8){const x=lon2x(a[0]),y=lat2y(a[1]),mpu=mpuAt(a[1]),m=r*1000/mpu,fl=v=>Math.floor(v/EXT),out=new Map();
 const C={city:1,town:1,village:1,hamlet:1};const jobs=[];
 for(let tx=fl(x-m);tx<=fl(x+m);tx++)for(let ty=fl(y-m);ty<=fl(y+m);ty++)jobs.push(getTile('b',Z,tx,ty).then(t=>[tx,ty,t]));
 for(const [tx,ty,t] of await Promise.all(jobs))for(const ft of t.place?t.place.features:[]){if(!C[ft.props.class]||!ft.props.name)continue;const [px,py]=ft.lines[0][0],X=tx*EXT+px,Y=ty*EXT+py,d=Math.hypot(X-x,Y-y)*mpu/1000;
  if(d<=r&&!out.has(ft.props.name))out.set(ft.props.name,{n:ft.props.name,lo:x2lon(X),la:y2lat(Y),c:ft.props.class,d})}
 return [...out.values()].sort((p,q)=>p.d-q.d)}
// --- haltes rond een punt (r km): bushaltes en stations uit de poi-laag van OpenFreeMap (pas op z14 compleet) ---
// [{n, k: 'bus'|'trein', la, lo, d (km hemelsbreed)}], dichtstbij eerst; per naam alleen de dichtstbijzijnde
async function stops(a,r=3){const ZP=14,f=Math.pow(2,Z-ZP),x=lon2x(a[0])/f,y=lat2y(a[1])/f,m=r*1000/(mpuAt(a[1])*f),fl=v=>Math.floor(v/EXT),out=new Map(),jobs=[];
 for(let tx=fl(x-m);tx<=fl(x+m);tx++)for(let ty=fl(y-m);ty<=fl(y+m);ty++)jobs.push(getTile('p',ZP,tx,ty).then(t=>[tx,ty,t]));
 for(const [tx,ty,t] of await Promise.all(jobs))for(const ft of t.poi?t.poi.features:[]){const c=ft.props.class,sc=ft.props.subclass;
  const k=c==='bus'||sc==='bus_stop'||sc==='bus_station'?'bus':(c==='railway'&&(sc==='station'||sc==='halt'))?'trein':null;if(!k)continue;
  const [px,py]=ft.lines[0][0],X=(tx*EXT+px)*f,Y=(ty*EXT+py)*f,d=Math.hypot(X-x*f,Y-y*f)*mpuAt(a[1])/1000;if(d>r)continue;
  const n=ft.props.name||(k==='bus'?'Bushalte':'Station'),o=out.get(n+k);if(!o||d<o.d)out.set(n+k,{n,k,la:y2lat(Y),lo:x2lon(X),d})}
 return [...out.values()].sort((p,q)=>p.d-q.d)}
// --- fastest route between two lng/lat points ---
async function route(a,b,opt={}){
 const ax=lon2x(a[0]),ay=lat2y(a[1]),bx=lon2x(b[0]),by=lat2y(b[1]);
 const d=Math.hypot(ax-bx,ay-by),mpu=mpuAt(a[1]);
 if(d*mpu>MAXKM*1000)throw new Error('ver');
 const m=Math.max(Math.min(d*0.35,4200/mpu),1500/mpu);
 const g=await graph(Math.floor((Math.min(ax,bx)-m)/EXT),Math.floor((Math.max(ax,bx)+m)/EXT),Math.floor((Math.min(ay,by)-m)/EXT),Math.floor((Math.max(ay,by)+m)/EXT),mpu,!!opt.lift,!!opt.weg);
 const {NX,NY,adj}=g,lim=opt.snap||400;
 const A=nearest(g,ax,ay,opt.snapA||lim),B=nearest(g,bx,by,opt.snapB||lim);
 if(!A.size||!B.size)throw new Error('geenpad');
 let na=null,nb=null;for(const [c,n] of A){const o=B.get(c);if(o&&(!na||n.d+o.d<na.d+nb.d)){na=n;nb=o}}
 if(!na)throw new Error('geenverbinding');
 const s=split(g,na),t=split(g,nb),ds=na.d,dt=nb.d;
 // both points on the same edge: connect them directly
 if(na.p===nb.p&&na.e===nb.e){const l=Math.hypot(NX[s]-NX[t],NY[s]-NY[t])*mpu,[,,f,sc,c]=na.e;adj[s].push([t,l,f,sc,c]);adj[t].push([s,l,f,sc,c])}
 const N=NX.length;
 // height per node, smoothed along the paths; without height data the route is found on distance
 let E=new Float64Array(N);
 try{E=await heights(NX,NY);for(let k=0;k<2;k++){const F=new Float64Array(N);for(let i=0;i<N;i++){let q=E[i],n=1;for(const e of adj[i])if(e[1]<60){q+=E[e[0]];n++}F[i]=q/n}E=F}}catch(e){E=new Float64Array(N)}
 const cost=(u,e)=>{if(e[4]==='lift')return e[5];const h=e[1]/4000,z=E[e[0]]-E[u],v=z>0?z/300:-z/500;return (h>v?h+v/2:v+h/2)*e[2]};
 // dijkstra with binary heap
 const dist=new Float64Array(N).fill(Infinity),prev=new Int32Array(N).fill(-1),pe=new Array(N);dist[s]=0;
 const H=[[0,s]];const push=e=>{H.push(e);let i=H.length-1;while(i){const p=(i-1)>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}};
 const pop=()=>{const top=H[0],last=H.pop();if(H.length){H[0]=last;let i=0;for(;;){const l=2*i+1,r=l+1;let m=i;if(l<H.length&&H[l][0]<H[m][0])m=l;if(r<H.length&&H[r][0]<H[m][0])m=r;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}}return top};
 while(H.length){const [dd,u]=pop();if(dd>dist[u])continue;if(u===t)break;for(const e of adj[u]){const v=e[0],nd=dd+cost(u,e);if(nd<dist[v]){dist[v]=nd;prev[v]=u;pe[v]=e;push([nd,v])}}}
 if(!isFinite(dist[t]))throw new Error('geenverbinding');
 const path=[],edges=[];for(let v=t;v!==-1;v=prev[v]){path.push(v);if(pe[v])edges.push(pe[v])}path.reverse();edges.reverse();
 let len=0,T=0,sl=[0,0,0,0,0,0,0],road=0,tun=0,vf=false;const lift=[];
 for(let k=0;k<edges.length;k++){const e=edges[k];if(e[4]==='lift'){const u=path[k],v=path[k+1];lift.push({n:e[6],c:e[7],km:e[1]/1000,t:e[5],up:Math.max(0,Math.round(E[v]-E[u])),dn:Math.max(0,Math.round(E[u]-E[v])),i:k+1,a:[y2lat(NY[u]),x2lon(NX[u])],b:[y2lat(NY[v]),x2lon(NX[v])]});continue}
  len+=e[1];sl[e[3]]+=e[1];if(e[4]==='road'||e[4]==='tunnel')road+=e[1];if(e[4]==='tunnel')tun+=e[1];if(e[4]==='ferrata')vf=true}
 for(let k=6;k>0;k--)if(sl[k]>=40){T=k;break}
 const line=[[a[1],a[0]],...path.map(i=>[y2lat(NY[i]),x2lon(NX[i])]),[b[1],b[0]]];
 return {g:line,km:(len+ds+dt)/1000,T,vf,unk:len?sl[0]/len:0,road:len?road/len:0,tun:tun/1000,lift}}
// --- elevation from terrarium tiles: Mapterhorn z11, 512 px (same pixel grid as z12 at 256 px) ---
const dem={};
async function demTile(x,y){const k=x+'/'+y;if(!dem[k])dem[k]=(async()=>{const r=await fetch(`https://tiles.mapterhorn.com/11/${x}/${y}.webp`);
 const bm=await createImageBitmap(await r.blob());const c=new OffscreenCanvas(512,512),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(bm,0,0);return g.getImageData(0,0,512,512).data})(),dem[k].catch(()=>delete dem[k]);return dem[k]}
// height in m for z13 tile coordinates (bilinear; one z11 pixel = 32 units)
async function heights(NX,NY){const U=EXT*4/512,T=new Map(),n=NX.length,out=new Float64Array(n);
 for(let i=0;i<n;i++){const x=NX[i]/U-.5,y=NY[i]/U-.5;for(const a of [0,1])for(const b of [0,1])T.set(((Math.floor(x)+a)>>9)+'/'+((Math.floor(y)+b)>>9),null)}
 await Promise.all([...T.keys()].map(async k=>T.set(k,await demTile(...k.split('/')))));
 const at=(x,y)=>{const d=T.get((x>>9)+'/'+(y>>9)),i=4*((y&511)*512+(x&511));return d[i]*256+d[i+1]+d[i+2]/256-32768};
 for(let i=0;i<n;i++){const x=NX[i]/U-.5,y=NY[i]/U-.5,X=Math.floor(x),Y=Math.floor(y),f=x-X,g=y-Y;
  out[i]=(at(X,Y)*(1-f)+at(X+1,Y)*f)*(1-g)+(at(X,Y+1)*(1-f)+at(X+1,Y+1)*f)*g}
 return out}
async function profile(g,km){const n=Math.max(2,Math.min(120,Math.round(km*1000/50)));
 const cum=[0];for(let i=1;i<g.length;i++){const dy=(g[i][0]-g[i-1][0])*110540,dx=(g[i][1]-g[i-1][1])*111320*Math.cos(g[i][0]*Math.PI/180);cum.push(cum[i-1]+Math.hypot(dx,dy))}
 const tot=cum[cum.length-1]||1,pts=[];let j=0;
 for(let k=0;k<n;k++){const d=tot*k/(n-1);while(j<g.length-2&&cum[j+1]<d)j++;const f=(d-cum[j])/((cum[j+1]-cum[j])||1);pts.push([g[j][0]+(g[j+1][0]-g[j][0])*f,g[j][1]+(g[j+1][1]-g[j][1])*f,d])}
 const es=await Promise.all(pts.map(async([la,lo])=>{const px=(lo+180)/360*2048*512,r=la*Math.PI/180,py=(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*2048*512;
  const d=await demTile(Math.floor(px/512),Math.floor(py/512)),i=4*((Math.floor(py)%512)*512+(Math.floor(px)%512));return d[i]*256+d[i+1]+d[i+2]/256-32768}));
 const sm=es.map((e,i)=>{let s=0,c=0;for(let k=Math.max(0,i-2);k<=Math.min(es.length-1,i+2);k++){s+=es[k];c++}return s/c});
 let up=0,dn=0;for(let i=1;i<sm.length;i++){const d=sm[i]-sm[i-1];if(d>0)up+=d;else dn-=d}
 return {p:pts.map((q,i)=>[q[2]/1000*(km*1000/tot),Math.round(sm[i])]),up:Math.round(up),dn:Math.round(dn)}}
window.PathRouter={route,profile,snap,place,places,stops,liftsNear,MAXKM};
})();
