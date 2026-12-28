// Path router in the browser: decodes z13 vector tiles (own path layer + OpenFreeMap roads), builds a graph and runs Dijkstra.
(function(){
const Z=13,EXT=4096;
// --- minimal protobuf / MVT decoder (lines only) ---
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
 if(type!==2||!geom)return null;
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
  const r=await fetch(url);if(!r.ok)return {};return decode(await r.arrayBuffer(),base==='o'?['path']:['transportation'])})();
 return cache[key]}
const lon2x=lo=>(lo+180)/360*Math.pow(2,Z)*EXT;
const lat2y=la=>{const r=la*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*Math.pow(2,Z)*EXT};
const x2lon=x=>x/(Math.pow(2,Z)*EXT)*360-180;
const y2lat=y=>{const n=Math.PI-2*Math.PI*y/(Math.pow(2,Z)*EXT);return 180/Math.PI*Math.atan(0.5*(Math.exp(n)-Math.exp(-n)))};
const ROADS={primary:4,secondary:3,tertiary:2.2,minor:1.4,service:1.3,unclassified:1.4,residential:1.4,living_street:1.3,pedestrian:1.2,track:1.05};
const SACF=[1,1,1,1.05,1.15,1.3,1.6];
// --- route between two lng/lat points ---
async function route(a,b,opt={}){
 const ax=lon2x(a[0]),ay=lat2y(a[1]),bx=lon2x(b[0]),by=lat2y(b[1]);
 const d=Math.hypot(ax-bx,ay-by);const mpu=40075016.7*Math.cos(a[1]*Math.PI/180)/(Math.pow(2,Z)*EXT);
 if(d*mpu>12000)throw new Error('ver');
 const m=Math.max(d*0.35,1500/mpu);
 const x0=Math.floor((Math.min(ax,bx)-m)/EXT),x1=Math.floor((Math.max(ax,bx)+m)/EXT),y0=Math.floor((Math.min(ay,by)-m)/EXT),y1=Math.floor((Math.max(ay,by)+m)/EXT);
 const jobs=[];for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++){jobs.push(getTile('o',Z,x,y).then(t=>[x,y,'o',t]));jobs.push(getTile('b',Z,x,y).then(t=>[x,y,'b',t]))}
 const tiles=await Promise.all(jobs);
 // graph
 const G=3,idx=new Map(),NX=[],NY=[],adj=[];
 const node=(x,y)=>{const k=Math.round(x/G)+','+Math.round(y/G);let i=idx.get(k);if(i===undefined){i=NX.length;idx.set(k,i);NX.push(x);NY.push(y);adj.push([])}return i};
 const add=(lines,ox,oy,f,s,c)=>{for(const ln of lines){let p=null;for(const [px,py] of ln){if(px<-64||py<-64||px>EXT+64||py>EXT+64){p=null;continue}
   const q=node(ox+px,oy+py);if(p!==null&&p!==q){const l=Math.hypot(NX[p]-NX[q],NY[p]-NY[q])*mpu;adj[p].push([q,l,l*f,s,c]);adj[q].push([p,l,l*f,s,c])}p=q}}};
 for(const [x,y,src,t] of tiles){const ox=x*EXT,oy=y*EXT;
  if(src==='o'&&t.path)for(const ft of t.path.features){const s=ft.props.s|0,c=ft.props.c;add(ft.lines,ox,oy,(c==='ferrata'?1.6:c==='steps'?1.1:c==='track'?1.05:1)*SACF[s],s,c)}
  if(src==='b'&&t.transportation)for(const ft of t.transportation.features){const c=ft.props.class;if(!ROADS[c]||c==='track'||ft.props.brunnel==='tunnel')continue;add(ft.lines,ox,oy,ROADS[c],0,'road')}}
 const N=NX.length;if(!N)throw new Error('geen');
 const near=(x,y)=>{let bi=-1,bd=1e18;for(let i=0;i<N;i++){const dd=(NX[i]-x)**2+(NY[i]-y)**2;if(dd<bd){bd=dd;bi=i}}return [bi,Math.sqrt(bd)*mpu]};
 const [s,ds]=near(ax,ay),[t,dt]=near(bx,by);
 if(ds>(opt.snap||400)||dt>(opt.snap||400))throw new Error('geenpad');
 // dijkstra with binary heap
 const dist=new Float64Array(N).fill(Infinity),prev=new Int32Array(N).fill(-1),pe=new Array(N);dist[s]=0;
 const H=[[0,s]];const push=e=>{H.push(e);let i=H.length-1;while(i){const p=(i-1)>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}};
 const pop=()=>{const top=H[0],last=H.pop();if(H.length){H[0]=last;let i=0;for(;;){const l=2*i+1,r=l+1;let m=i;if(l<H.length&&H[l][0]<H[m][0])m=l;if(r<H.length&&H[r][0]<H[m][0])m=r;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}}return top};
 while(H.length){const [dd,u]=pop();if(dd>dist[u])continue;if(u===t)break;for(const e of adj[u]){const v=e[0],nd=dd+e[2];if(nd<dist[v]){dist[v]=nd;prev[v]=u;pe[v]=e;push([nd,v])}}}
 if(!isFinite(dist[t]))throw new Error('geenverbinding');
 const path=[],edges=[];for(let v=t;v!==-1;v=prev[v]){path.push(v);if(pe[v])edges.push(pe[v])}path.reverse();edges.reverse();
 let len=0,T=0,sl=[0,0,0,0,0,0,0],road=0,vf=false;for(const e of edges){len+=e[1];sl[e[3]]+=e[1];if(e[4]==='road')road+=e[1];if(e[4]==='ferrata')vf=true}
 for(let k=6;k>0;k--)if(sl[k]>=40){T=k;break}
 const g=[[a[1],a[0]],...path.map(i=>[y2lat(NY[i]),x2lon(NX[i])]),[b[1],b[0]]];
 return {g,km:(len+ds+dt)/1000,T,vf,unk:len?sl[0]/len:0,road:len?road/len:0}}
// --- elevation from terrarium tiles: Mapterhorn z11, 512 px (same pixel grid as z12 at 256 px) ---
const dem={};
async function demTile(x,y){const k=x+'/'+y;if(!dem[k])dem[k]=(async()=>{const r=await fetch(`https://tiles.mapterhorn.com/11/${x}/${y}.webp`);
 const bm=await createImageBitmap(await r.blob());const c=new OffscreenCanvas(512,512),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(bm,0,0);return g.getImageData(0,0,512,512).data})();return dem[k]}
async function profile(g,km){const n=Math.max(2,Math.min(120,Math.round(km*1000/50)));
 const cum=[0];for(let i=1;i<g.length;i++){const dy=(g[i][0]-g[i-1][0])*110540,dx=(g[i][1]-g[i-1][1])*111320*Math.cos(g[i][0]*Math.PI/180);cum.push(cum[i-1]+Math.hypot(dx,dy))}
 const tot=cum[cum.length-1]||1,pts=[];let j=0;
 for(let k=0;k<n;k++){const d=tot*k/(n-1);while(j<g.length-2&&cum[j+1]<d)j++;const f=(d-cum[j])/((cum[j+1]-cum[j])||1);pts.push([g[j][0]+(g[j+1][0]-g[j][0])*f,g[j][1]+(g[j+1][1]-g[j][1])*f,d])}
 const es=await Promise.all(pts.map(async([la,lo])=>{const px=(lo+180)/360*2048*512,r=la*Math.PI/180,py=(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*2048*512;
  const d=await demTile(Math.floor(px/512),Math.floor(py/512)),i=4*((Math.floor(py)%512)*512+(Math.floor(px)%512));return d[i]*256+d[i+1]+d[i+2]/256-32768}));
 const sm=es.map((e,i)=>{let s=0,c=0;for(let k=Math.max(0,i-2);k<=Math.min(es.length-1,i+2);k++){s+=es[k];c++}return s/c});
 let up=0,dn=0;for(let i=1;i<sm.length;i++){const d=sm[i]-sm[i-1];if(d>0)up+=d;else dn-=d}
 return {p:pts.map((q,i)=>[q[2]/1000*(km*1000/tot),Math.round(sm[i])]),up:Math.round(up),dn:Math.round(dn)}}
window.PathRouter={route,profile};
})();
